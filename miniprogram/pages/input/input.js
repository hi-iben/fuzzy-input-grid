/**
 * input.js — 独立输入页（形态② · spec §四 4.1 input-view）
 *
 * 四态状态机：input（可编辑）→ loading（生成中，按钮禁用）→
 *   result（emit 后由结果页消费）／error（保留输入、不渲染半成品）。
 * 档位为静态标签「9 卡（3 主×3 位）」——primary_count 契约固定 3，无选择语义。
 * 复用 M5 data-source.load({mode:'generated'})，不改契约层、不做本地回退。
 */
'use strict';

const dataSource = require('../index/data-source.js');
const errors = require('../index/errors.js');
const flow = require('../index/flow.js');

const MAX_LEN = 500;
const TIER_LABEL = '9 卡（3 主×3 位）';

Page({
  data: {
    rawInput: '',
    charCount: 0,
    maxLen: MAX_LEN,
    tierLabel: TIER_LABEL,
    phase: 'input',          // input | loading | result | error
    error: null,
    submitDisabled: true
  },

  onInput(e) {
    const v = (e && e.detail && e.detail.value) || '';
    this.setData({
      rawInput: v,
      charCount: v.length,
      submitDisabled: !v.trim() || this.data.phase === 'loading'
    });
  },

  onSubmit() {
    const self = this;
    const raw = self.data.rawInput.trim();
    if (!raw) return;                       // 空输入拒提交（REQ-12）
    self.setData({ phase: 'loading', submitDisabled: true, error: null });
    return dataSource.load({ mode: 'generated', raw_input: raw }).then(function (payload) {
      // payload 已经过 M6→M7 生成；M3 校验交由结果页 onLoad 统一执行（单一校验点）
      flow.emitGenerated(payload);
      self.setData({ phase: 'result', submitDisabled: false });
      return payload;
    }).catch(function (err) {
      const fe = errors.fromError(err, 'M1-input');
      // 错误态保留输入，不渲染半成品（REQ-12）
      self.setData({ phase: 'error', error: fe.toJSON(), submitDisabled: false });
      return null;
    });
  },

  onRetry() {
    this.setData({ phase: 'input', error: null,
                   submitDisabled: !this.data.rawInput.trim() });
  }
});
