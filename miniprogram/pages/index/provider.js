/**
 * provider.js — M7 AI 提供者适配（T3 §9.2）
 *
 * 本地阶段：createProvider('local') 返回确定性模板生成器替身（无网络、可复现），
 *   用于验证数据路径与 gfig-ui/2.0 契约；与 Stage A「模型配假替身」先例一致。
 * 云端阶段：createProvider('cloud') 仅暴露接口形状，MUST NOT 在本地启用；
 *   真 API 接入属 S6（未授权），本文件不含任何平台云调用、网络请求或远程地址字面量。
 *
 * M7 不得静默换源：provider 不可用即抛 ProviderUnavailableError，交由 M6 上抛。
 */
'use strict';

const errors = require('./errors.js');

const SLOTS = ['left_alt', 'primary', 'right_alt'];
const PRIMARY_COUNT_MIN = 3;
const PRIMARY_COUNT_MAX = 3;

function buildCells(rawInput, primaryCount) {
  const cells = [];
  const focusLines = [
    '聚焦可执行步骤：把输入拆成可直接照做的动作序列，明确第一步与验收条件。',
    '聚焦约束与边界：列出不可逾越的限制、例外情形与冲突时的裁决顺序。',
    '聚焦留痕与复核：给出过程记录位置、复核节点与异常回退路径。',
    '聚焦协作与分工：明确责任人、交接口径与同步节奏。'
  ];
  const stances = [
    '以稳妥优先的方案展开',
    '以效率优先的方案展开',
    '以可追溯优先的方案展开'
  ];
  for (let p = 0; p < primaryCount; p++) {
    SLOTS.forEach(function (slot, v) {
      const focus = focusLines[p % focusLines.length];
      const stance = stances[v];
      const text = '原始输入：' + rawInput + '。' + stance + '；' + focus +
        ' 本条为完整可直接使用的方案文本，非摘要、非骨架、非关键词列表，' +
        '包含目标、步骤、边界与验收口径四部分，可复制到下游直接使用。';
      cells.push({
        id: 'P' + (p + 1) + '-' + slot,
        primary_index: p,
        slot: slot,
        slot_index: v,
        is_primary: slot === 'primary',
        label: 'P' + (p + 1) + ' · ' + (slot === 'primary' ? '主结果' : (v === 0 ? '备选左' : '备选右')),
        content_kind: 'full_input',
        full_input: text
      });
    });
  }
  return cells;
}

/** 确定性本地替身：同输入必得同 payload（不依赖时间、随机数、网络）。 */
function generateLocal(request) {
  if (!request || typeof request.raw_input !== 'string' || !request.raw_input.trim()) {
    throw errors.make(errors.CODES.INVALID_REQUEST,
      'raw_input 必须为非空字符串', 'M7', false);
  }
  const raw = request.raw_input.trim();
  let count = request.primaryCount;
  if (count === undefined || count === null) count = 3;
  if (!Number.isInteger(count) || count < PRIMARY_COUNT_MIN || count > PRIMARY_COUNT_MAX) {
    throw errors.make(errors.CODES.INVALID_REQUEST,
      'primaryCount 仅允许 3（3 主×3 位＝9 卡；6/9/12 属 PC 契约，不得映射）', 'M7', false);
  }
  return {
    schema_version: 'gfig-ui/2.0',
    raw_input: raw,
    generated_at: 'local-deterministic',
    grid: { primary_count: count, slots: SLOTS.slice() },
    cells: buildCells(raw, count)
  };
}

function createProvider(kind) {
  if (kind === 'local') {
    return { kind: 'local', generate: generateLocal };
  }
  if (kind === 'cloud') {
    // 接口形状占位；S6 未授权，调用即报错，不在本地静默降级。
    return {
      kind: 'cloud',
      generate: function () {
        throw errors.make(errors.CODES.PROVIDER_UNAVAILABLE,
          'cloud provider 属 S6，未授权不得在本地调用', 'M7', false);
      }
    };
  }
  throw errors.make(errors.CODES.PROVIDER_UNAVAILABLE,
    '未知 provider kind: ' + String(kind), 'M7', false);
}

module.exports = {
  createProvider: createProvider,
  generateLocal: generateLocal,
  SLOTS: SLOTS,
  PRIMARY_COUNT_MIN: PRIMARY_COUNT_MIN,
  PRIMARY_COUNT_MAX: PRIMARY_COUNT_MAX
};
