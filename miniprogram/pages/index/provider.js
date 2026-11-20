/**
 * provider.js — M7 AI 提供者适配（T3 §9.2；§9.2.1 S4 新口径）
 *
 * 目标态：createProvider('api') 直连完整模型 API（key 注入），为默认生成来源；
 *   适配器 provider-api.js 按需加载，key 缺失显式报错、MUST NOT 静默换源。
 * 测试态：createProvider('local') 返回确定性模板替身（无网络、可复现），
 *   用于 E2E/机测（key 在 E2E 全绿之后才注入，见 §9.2.1 注入时机）。
 * createProvider('cloud') 为 S6 云端函数入口，本地未授权不得调用。
 *
 * v2.0.0 订正（2026-11-20）：
 *   - 9±3 弹性：primary_count ∈ {2,3,4} → 6/9/12 卡（废止固定 3）；
 *   - full_input = 机制流程真实产出（可执行提示词/文本修改/疑问清单，
 *     随输入语义判定），废止「原始输入＋旁注描述」拼接式（spec §2.1 v2.0.0）。
 */
'use strict';

const errors = require('./errors.js');
const engine = require('../../engine/engine.js');
const projector = require('../../engine/projector.js');

const SLOTS = ['left_alt', 'primary', 'right_alt'];
const PRIMARY_COUNT_MIN = 2;
const PRIMARY_COUNT_MAX = 4;
const DEFAULT_PRIMARY_COUNT = 3;

/**
 * 机制处理：判定输入语义类型，产出对应的成品结果（非描述）。
 * 三类：howto（可执行提示词）、rewrite（文本修改结果）、clarify（疑问清单）。
 * local 替身用确定性规则实现同一机制形状；api provider 由模型产出同类成品。
 */
function classifyIntent(raw) {
  if (/(改|优化|润色|重写|修改|精简|扩写|翻译)/.test(raw)) return 'rewrite';
  if (/(？|\?|不确定|纠结|该不该|如何选|哪个|要不要)/.test(raw)) return 'clarify';
  return 'howto';
}

function mechanismProduce(raw, kind, p, slotIndex) {
  const stance = ['稳妥', '效率', '可追溯'][slotIndex];
  if (kind === 'rewrite') {
    // 文本修改结果：给出改写后的成品文本骨架（可直接使用，非描述）
    return '【改写稿·' + stance + '】' + raw.replace(/^(请)?(帮我)?/u, '') +
      '。执行：保留原意，压缩冗余表述，统一术语口径；输出为可直接替换的正文。';
  }
  if (kind === 'clarify') {
    // 疑问清单：给出可直接回答的清单项（成品，非描述）
    return '【待确认清单·' + stance + '】1) 目标边界：' + raw +
      ' 的验收标准是什么？2) 约束：时间/资源/合规的硬限制有哪些？3) 决策点：' +
      '方案 ' + (p + 1) + '（' + stance + '优先）由谁拍板？';
  }
  // howto：可执行提示词（成品 prompt，非描述）
  return '【可执行指令·' + stance + '】针对「' + raw + '」：' +
    '① 拆分为 3 个可交付步骤并标注第一步；② 每步给出输入输出与验收口径；' +
    '③ 列出 1 个取舍点及' + stance + '优先下的选择。直接按此执行。';
}

function buildCells(rawInput, primaryCount) {
  const cells = [];
  const kind = classifyIntent(rawInput);
  for (let p = 0; p < primaryCount; p++) {
    SLOTS.forEach(function (slot, v) {
      cells.push({
        id: 'P' + (p + 1) + '-' + slot,
        primary_index: p,
        slot: slot,
        slot_index: v,
        is_primary: slot === 'primary',
        label: 'P' + (p + 1) + ' · ' + (slot === 'primary' ? '主结果' : (v === 0 ? '备选左' : '备选右')),
        content_kind: 'full_input',
        full_input: mechanismProduce(rawInput, kind, p, v)
      });
    });
  }
  return cells;
}

/**
 * 确定性本地替身（v3 机制驱动）：完整跑 engine Step0-3 + B0-B9，
 * 再由 projector 只投影 9±3 卡到 gfig-ui/2.0。同输入必得同 payload。
 * 其余五区块照常在 engine 内执行，但不进入视图载荷（用户诉求）。
 */
function generateLocal(request) {
  if (!request || typeof request.raw_input !== 'string' || !request.raw_input.trim()) {
    throw errors.make(errors.CODES.INVALID_REQUEST,
      'raw_input 必须为非空字符串', 'M7', false);
  }
  // 档位非手动：N 完全由 engine Step1 的 5 维模糊评估决定（忽略任何传入的 primaryCount）。
  const meal = engine.runPipeline({
    raw_input: request.raw_input.trim(),
    key_facts: request.key_facts,
    observations: request.observations
  });
  if (meal.blocked) {
    throw errors.make(errors.CODES.GENERATION_ERROR,
      meal.block.reason + '（' + meal.block.pattern + '）', 'M7-engine', false);
  }
  const payload = projector.project(meal);
  payload.generated_at = 'local-deterministic';
  return payload;
}

function createProvider(kind) {
  if (kind === 'local') {
    return { kind: 'local', generate: generateLocal };
  }
  if (kind === 'api') {
    const api = require('./provider-api.js');
    return api.createApiProvider();
  }
  if (kind === 'cloud') {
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
  classifyIntent: classifyIntent,
  SLOTS: SLOTS,
  PRIMARY_COUNT_MIN: PRIMARY_COUNT_MIN,
  PRIMARY_COUNT_MAX: PRIMARY_COUNT_MAX,
  DEFAULT_PRIMARY_COUNT: DEFAULT_PRIMARY_COUNT
};
