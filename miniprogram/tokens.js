/**
 * tokens.js — 视觉设计值唯一真源（spec §四 4.1，REQ-13 可机检）
 *
 * 与 tokens.wxss MUST 同源：本文件持设计值（供 Node 机检/对比度实算），
 * wxss 持样式投影（供小程序渲染）。两处任一改动 MUST 同步。
 * 页面 wxss MUST 用 var(--token)，MUST NOT 硬编码色值/字号（静态扫描判据）。
 */
'use strict';

const TOKENS = Object.freeze({
  color: Object.freeze({
    primary: '#185FA5', text: '#1F2329', textSub: '#5F6368', textHint: '#8A8F98',
    surface: '#FFFFFF', card: '#F7F8FA', border: '#D9DCE1',
    error: '#B3261E', success: '#1A6B57'
  }),
  dark: Object.freeze({
    primary: '#7FB0E8', text: '#E8EAED', textSub: '#9AA0A6', textHint: '#8A8F98',
    surface: '#12141A', card: '#1C1F26', border: '#3A3F4A',
    error: '#F2B8B5', success: '#7BD0BC'
  }),
  fontSize: Object.freeze({ hint: 11, label: 12, body: 14, title: 16, display: 20 }),
  radius: Object.freeze({ card: 12, btn: 8, chip: 16 }),
  spacing: Object.freeze({ s1: 4, s2: 8, s3: 12, s4: 16, s6: 24 }),
  tapMin: 44
});

module.exports = { TOKENS: TOKENS };
