/**
 * input.js — 独立输入页（形态② · spec §四 4.1 input-view）
 *
 * v3 订正（2026-11-20）：
 *   - 档位非手动：删除 tier picker，N 完全由 engine Step1 五维评估决定；
 *   - 字数上限 10000（超限提示并截断），去除 500 字限制；
 *   - 发送/生成按钮置于输入框内右置，随键盘弹性（布局在 wxml/wxss）；
 *   - 生成成功即自动跳结果页（REQ-14）。
 */
'use strict';

const dataSource = require('../index/data-source.js');
const errors = require('../index/errors.js');
const flow = require('../index/flow.js');

const MAX_LEN = 10000;   // v3：字数不限/10000，超限提示并截断

Page({
  data: {
    rawInput: '',
    charCount: 0,
    maxLen: MAX_LEN,
    inputHeight: 44,          // 内容驱动的高度（非固定）：空态紧凑→随内容增高→上限后滚动
    phase: 'input',          // input | loading | result | error
    error: null,
    submitDisabled: true,
    // 单一键盘高度状态源（wx.onKeyboardHeightChange）：容器高度按视口−键盘高计算，
    // 输入区恒浮于键盘上边界之上，避免被输入法确认条/上边界覆盖。
    keyboardHeight: 0
  },

  onLoad() {
    if (wx.onKeyboardHeightChange) wx.onKeyboardHeightChange(this.onKeyboardHeight);
  },

  onUnload() {
    if (wx.offKeyboardHeightChange) wx.offKeyboardHeightChange(this.onKeyboardHeight);
  },

  onKeyboardHeight(e) {
    const h = (e && e.detail && e.detail.height) || 0;
    if (h !== this.data.keyboardHeight) this.setData({ keyboardHeight: h });
  },

  // 按内容估算高度：44px 下限，每行约 22px（14px 字号 × 1.6 行高），上限 48vh。
  // textarea auto-height 增高后不会因清空而收缩，故用显式高度绑定实现双向弹性。
  calcHeight(text) {
    const lines = Math.max(1, String(text || '').split('\n').length);
    const wrapped = Math.ceil(String(text || '').length / 24); // 约 24 字/行（窄屏折行估算）
    const rowCount = Math.max(lines, wrapped);
    const max = Math.round(0.48 * (typeof wx !== 'undefined' && wx.getSystemInfoSync
      ? wx.getSystemInfoSync().windowHeight : 800));
    return Math.min(max, Math.max(44, rowCount * 22 + 16));
  },

  onInput(e) {
    let v = (e && e.detail && e.detail.value) || '';
    let overflow = false;
    if (v.length > MAX_LEN) { v = v.slice(0, MAX_LEN); overflow = true; }  // 超限截断
    this.setData({
      rawInput: v,
      charCount: v.length,
      inputHeight: this.calcHeight(v),
      overflow: overflow,
      submitDisabled: !v.trim() || this.data.phase === 'loading'
    });
  },

  onSubmit() {
    const self = this;
    const raw = self.data.rawInput.trim();
    if (!raw) return;
    self.setData({ phase: 'loading', submitDisabled: true, error: null });
    // 不传 primaryCount：档位由 engine 机制判定
    return dataSource.load({ mode: 'generated', raw_input: raw })
      .then(function (payload) {
        flow.emitGenerated(payload);
        self.setData({ phase: 'result', submitDisabled: false });
        wx.redirectTo({
          url: '/pages/index/index',
          fail: function (err) {
            self.setData({ phase: 'error',
              error: { code: 'NAV_FAIL', message: '生成成功但跳转失败：' + ((err && err.errMsg) || '未知') },
              submitDisabled: false });
          }
        });
        return payload;
      })
      .catch(function (err) {
        const fe = errors.fromError(err, 'M1-input');
        self.setData({ phase: 'error', error: fe.toJSON(), submitDisabled: false });
        return null;
      });
  },

  onRetry() {
    this.setData({ phase: 'input', error: null,
                   submitDisabled: !this.data.rawInput.trim() });
  }
});
