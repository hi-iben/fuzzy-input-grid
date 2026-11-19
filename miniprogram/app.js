/**
 * app.js — 云开发初始化（AI 会话页所需；九宫格既有链路不依赖云）
 * 仅 init，不做任何网络请求/跳转；鉴权随云开发环境上下文，前端零 key。
 */
App({
  onLaunch() {
    if (!wx.cloud) return;
    try {
      wx.cloud.init({
        env: 'prod-yourproject-d1edkf3f389a566',
        traceUser: false
      });
    } catch (e) {
      // 云初始化失败不阻断九宫格本地功能；chat 页会给出明确错误
      console.error('[app] cloud init failed', (e && e.message) || e);
    }
  }
});
