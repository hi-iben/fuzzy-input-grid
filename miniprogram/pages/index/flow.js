/**
 * flow.js — 页面间数据流通道（E 段输入页接入）
 *
 * 设计约束：
 * - 小程序侧：输入页 emit → 结果页 consume，走内存通道，MUST NOT 调用本地页面跳转 API
 *   （REQ-07 无下游跳转；spec REQ-07 订正注：输入页→结果页属本地导航，不在禁令内，
 *    但本实现用事件通道更彻底——连本地跳转 API 都不触发，E10 零调用判据不破）。
 * - Node 侧：同一模块可被 require，E2E 用真实总线验证跨页数据流。
 * - 只传已生成的 payload，不传「待确认」标志（总纲交接契约 A 纪律）。
 */
'use strict';

let pending = null;

/** 输入页生成成功后调用：写入待消费 payload。 */
function emitGenerated(payload) {
  pending = payload;
}

/** 结果页 onLoad/onShow 调用：取出并清空；无待消费返回 null。 */
function consumeGenerated() {
  const p = pending;
  pending = null;
  return p;
}

/** 仅供测试：当前是否有待消费项（不消费）。 */
function hasPending() {
  return pending !== null;
}

module.exports = {
  emitGenerated: emitGenerated,
  consumeGenerated: consumeGenerated,
  hasPending: hasPending
};
