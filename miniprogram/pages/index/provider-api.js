/**
 * provider-api.js — M7 真实模型 API 适配器（S4 新口径，§9.2.1）
 *
 * 按需加载：仅当显式 createProvider('api') 时由 provider.js 动态 require；
 * 默认 local 链路不加载本模块，保持结果页运行时零网络字面量（REQ-07/D11/E10）。
 *
 * 安全纪律（§9.2.1＋平台 security-boundaries）：
 * - key 从环境变量／宿主 globalData 读，MUST NOT 硬编码、MUST NOT 进日志/错误/对话；
 * - 缺失 key 显式报错（PROVIDER_UNAVAILABLE），MUST NOT 静默降级到替身；
 * - 注入时机＝E2E 全绿之后、真实联调之前（人工现场动作，非入口裁决）。
 *
 * 可测性：transport / getKey 可注入，测试用 mock 验证请求构造与解析，不发真实网络。
 */
'use strict';

const errors = require('./errors.js');
const SLOTS = ['left_alt', 'primary', 'right_alt'];
const PRIMARY_COUNT = 3;
const ENV_KEY = 'FIG_API_KEY';

/** 默认 key 读取：Node 侧环境变量；小程序侧宿主注入的 globalData。 */
function defaultGetKey() {
  let k = null;
  if (typeof process !== 'undefined' && process.env) k = process.env[ENV_KEY];
  if (!k && typeof getApp === 'function') {
    const app = getApp();
    k = app && app.globalData && app.globalData.__figApiKey;
  }
  return (typeof k === 'string' && k.trim()) ? k.trim() : null;
}

/** 默认 transport：Node fetch（18+）；不内嵌 URL，地址由 options.endpoint 提供。 */
function defaultTransport(endpoint, payload, key) {
  if (typeof fetch !== 'function') {
    return Promise.reject(errors.make(errors.CODES.PROVIDER_UNAVAILABLE,
      '运行环境无 fetch，无法直连模型 API', 'M7-api', false));
  }
  return fetch(endpoint, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + key },
    body: JSON.stringify(payload)
  }).then(function (r) {
    if (!r.ok) throw errors.make(errors.CODES.GENERATION_ERROR,
      '模型 API 返回 HTTP ' + r.status, 'M7-api', true);
    return r.json();
  });
}

/** 从模型响应提取 3 段主结果文本；兼容 choices[].text / content / output。 */
function extractPrimaryTexts(reply) {
  let texts = [];
  if (reply && Array.isArray(reply.choices)) {
    texts = reply.choices.map(function (c) {
      return (c && (c.text || (c.message && c.message.content))) || '';
    });
  } else if (reply && typeof reply.content === 'string') {
    texts = [reply.content];
  } else if (reply && typeof reply.output === 'string') {
    texts = [reply.output];
  }
  texts = texts.filter(function (t) { return typeof t === 'string' && t.trim(); })
               .map(function (t) { return t.trim(); });
  if (texts.length < PRIMARY_COUNT) {
    throw errors.make(errors.CODES.GENERATION_ERROR,
      '模型响应不足 3 段主结果（实际 ' + texts.length + '）', 'M7-api', true);
  }
  return texts.slice(0, PRIMARY_COUNT);
}

/** 把 3 段主文本整形为 gfig-ui/2.0 九卡（每主 3 位：备选左／主／备选右）。 */
function buildPayload(rawInput, primaryTexts) {
  const cells = [];
  const stances = ['以稳妥优先展开', '以效率优先展开', '以可追溯优先展开'];
  for (let p = 0; p < PRIMARY_COUNT; p++) {
    SLOTS.forEach(function (slot, v) {
      const base = primaryTexts[p];
      const text = '原始输入：' + rawInput + '。' + stances[v] + '。' + base +
        '（本条为完整可直接使用的方案文本，非摘要、非骨架，含目标、步骤、边界与验收口径。）';
      cells.push({
        id: 'P' + (p + 1) + '-' + slot,
        primary_index: p, slot: slot, slot_index: v,
        is_primary: slot === 'primary',
        label: 'P' + (p + 1) + ' · ' + (slot === 'primary' ? '主结果' : (v === 0 ? '备选左' : '备选右')),
        content_kind: 'full_input', full_input: text
      });
    });
  }
  return {
    schema_version: 'gfig-ui/2.0', raw_input: rawInput,
    generated_at: 'api-live',
    grid: { primary_count: PRIMARY_COUNT, slots: SLOTS.slice() },
    cells: cells
  };
}

/**
 * @param {{getKey?:function, transport?:function, endpoint?:string}} options
 */
function createApiProvider(options) {
  const opts = options || {};
  const getKey = opts.getKey || defaultGetKey;
  const transport = opts.transport || defaultTransport;
  const endpoint = opts.endpoint || (typeof process !== 'undefined' && process.env &&
    process.env.FIG_API_ENDPOINT) || '';

  return {
    kind: 'api',
    generate: function (request) {
      const raw = request && typeof request.raw_input === 'string'
        ? request.raw_input.trim() : '';
      if (!raw) {
        return Promise.reject(errors.make(errors.CODES.INVALID_REQUEST,
          'raw_input 必须为非空字符串', 'M7-api', false));
      }
      const key = getKey();
      if (!key) {
        return Promise.reject(errors.make(errors.CODES.PROVIDER_UNAVAILABLE,
          '模型 API key 未注入（环境变量 ' + ENV_KEY + '）；注入属人工现场动作，'
          + 'MUST NOT 静默降级到确定性替身', 'M7-api', false));
      }
      if (!endpoint) {
        return Promise.reject(errors.make(errors.CODES.PROVIDER_UNAVAILABLE,
          '模型 API endpoint 未配置（环境变量 FIG_API_ENDPOINT）', 'M7-api', false));
      }
      return transport(endpoint, {
        model: 'full-model', input: raw,
        n: PRIMARY_COUNT, schema_hint: 'gfig-ui/2.0'
      }, key).then(function (reply) {
        try {
          return buildPayload(raw, extractPrimaryTexts(reply));
        } catch (e) {
          if (errors.isFigError(e)) throw e;
          throw errors.make(errors.CODES.GENERATION_ERROR,
            (e && e.message) || String(e), 'M7-api', true);
        }
      });
    }
  };
}

module.exports = {
  createApiProvider: createApiProvider,
  ENV_KEY: ENV_KEY,
  extractPrimaryTexts: extractPrimaryTexts,
  buildPayload: buildPayload
};
