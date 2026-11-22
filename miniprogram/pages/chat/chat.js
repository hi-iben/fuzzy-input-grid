/**
 * chat.js — 独立 AI 会话页（新增功能域，与九宫格结果页隔离）
 *
 * 通道：wx.cloud.callFunction('chat') → 云函数 app.ai()（鉴权随环境，前端零 key）。
 * 不改结果页/输入页既有逻辑，11 道门禁（E10/REQ-07 等）只约束 index/input，不受影响。
 * 多轮 messages 本地维护；空输入拒提交；错误态保留输入、不渲染半成品。
 */
'use strict';

const MAX_LEN = 500;
const MAX_ROUNDS = 15;

Page({
  data: {
    messages: [],       // [{role:'user'|'assistant', content}]
    draft: '',
    charCount: 0,
    maxLen: MAX_LEN,
    loading: false,
    error: null,
    scrollToId: '',
    // 纯视图状态（方案A）：仅驱动三档容器显隐，不参与任何业务判断
    focused: false,
    expanded: false,
    // 单一键盘高度状态源（官方 wx.onKeyboardHeightChange）：
    // 键盘弹起时页面可视高度收缩，输入区按此上移，避免被输入法上边界（含确认条）覆盖。
    // 禁止再依赖 100vh 静态假设或仅靠 adjust-position 自动位移。
    keyboardHeight: 0
  },
  _seq: 0,

  // --- 纯视图事件：只改 focused / expanded，不触碰 data 契约与业务逻辑 ---
  onFocus() { this.setData({ focused: true }); },
  onBlur() { this.setData({ focused: false }); },
  onToggleExpand() { this.setData({ expanded: !this.data.expanded }); },

  // 键盘高度变化（官方推荐事件，基础库 2.7.0+）：作为布局唯一依据
  onKeyboardHeight(e) {
    const h = (e && e.detail && e.detail.height) || 0;
    if (h !== this.data.keyboardHeight) this.setData({ keyboardHeight: h });
  },

  onUnload() {
    if (wx.offKeyboardHeightChange) wx.offKeyboardHeightChange(this.onKeyboardHeight);
  },

  onLoad() {
    // 注册键盘高度监听（单一键盘高度状态源；注销见 onUnload）
    if (wx.onKeyboardHeightChange) wx.onKeyboardHeightChange(this.onKeyboardHeight);
    if (!wx.cloud) {
      this.setData({ error: '当前基础库不支持云开发，请用 2.2.3+ 基础库' });
      return;
    }
    // 云开发环境由 app.js 统一 init（见 app.js onLaunch）
  },

  onInput(e) {
    const v = (e && e.detail && e.detail.value) || '';
    this.setData({
      draft: v,
      charCount: v.length,
      error: null
    });
  },

  onSubmit() {
    const self = this;
    const text = self.data.draft.trim();
    if (!text || self.data.loading) return;

    const history = self.data.messages.slice(-MAX_ROUNDS);
    const nextMessages = history.concat([
      { role: 'user', content: text },
      { role: 'assistant', content: '' }
    ]);
    const assistantIdx = nextMessages.length - 1;
    self.setData({
      messages: nextMessages,
      draft: '',
      charCount: 0,
      loading: true,
      error: null,
      scrollToId: 'msg-' + assistantIdx
    });

    // 发给云函数时不带空的 assistant 占位
    const payload = nextMessages.slice(0, -1).map(function (m) {
      return { role: m.role, content: m.content };
    });

    wx.cloud.callFunction({
      name: 'chat',
      data: { messages: payload }
    }).then(function (res) {
      const r = (res && res.result) || {};
      if (r.code === 0 && typeof r.reply === 'string' && r.reply.trim()) {
        self.setData({
          ['messages[' + assistantIdx + '].content']: r.reply,
          loading: false
        });
      } else {
        const err = r.error || {};
        self.setData({
          ['messages[' + assistantIdx + '].content']: '',
          loading: false,
          error: (err.code ? '[' + err.code + '] ' : '') +
                 (err.message || (r.code === 0 ? '模型返回空内容，请重试' : 'AI 调用失败'))
        });
        // 失败时移除空的 assistant 占位，避免对话气泡残留
        const msgs = self.data.messages.slice();
        msgs.splice(assistantIdx, 1);
        self.setData({ messages: msgs });
      }
    }).catch(function (e) {
      self.setData({
        loading: false,
        error: (e && e.errMsg) || (e && e.message) || '云函数调用失败'
      });
      const msgs = self.data.messages.slice();
      if (msgs[assistantIdx] && !msgs[assistantIdx].content) {
        msgs.splice(assistantIdx, 1);
        self.setData({ messages: msgs });
      }
    });
  },

  onClear() {
    this.setData({ messages: [], draft: '', charCount: 0, error: null, scrollToId: '' });
  }
});
