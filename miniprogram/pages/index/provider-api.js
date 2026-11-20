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
const DEFAULT_PRIMARY_COUNT = 3;
const PRIMARY_COUNT_MIN = 2;
const PRIMARY_COUNT_MAX = 4;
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

/** 从模型响应提取 N 段主结果文本；兼容 choices[].text / content / output。 */
function extractPrimaryTexts(reply, count) {
  const n = Number.isInteger(count) ? count : DEFAULT_PRIMARY_COUNT;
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
  if (texts.length < n) {
    throw errors.make(errors.CODES.GENERATION_ERROR,
      '模型响应不足 ' + n + ' 段主结果（实际 ' + texts.length + '）', 'M7-api', true);
  }
  return texts.slice(0, n);
}

/**
 * 把 N 段机制产出的主文本整形为 gfig-ui/2.0 卡（每主 3 位）。
 * v2.0.0：full_input 直接取模型产出文本（机制处理结果），MUST NOT 拼接原始输入/旁注描述。
 * 若模型只给 n 段主结果，则 3 个位共享该主文本（由请求 prompt 要求模型给出 stance 变体）。
 */
function buildPayload(rawInput, primaryTexts) {
  const cells = [];
  const n = primaryTexts.length;
  for (let p = 0; p < n; p++) {
    SLOTS.forEach(function (slot, v) {
      const base = primaryTexts[p];
      cells.push({
        id: 'P' + (p + 1) + '-' + slot,
        primary_index: p, slot: slot, slot_index: v,
        is_primary: slot === 'primary',
        label: 'P' + (p + 1) + ' · ' + (slot === 'primary' ? '主结果' : (v === 0 ? '备选左' : '备选右')),
        content_kind: 'full_input', full_input: base
      });
    });
  }
  return {
    schema_version: 'gfig-ui/2.0', raw_input: rawInput,
    generated_at: 'api-live-v2',
    grid: { primary_count: n, slots: SLOTS.slice() },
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
      let count = (request && request.primaryCount) || DEFAULT_PRIMARY_COUNT;
      if (!Number.isInteger(count) || count < PRIMARY_COUNT_MIN || count > PRIMARY_COUNT_MAX) {
        return Promise.reject(errors.make(errors.CODES.INVALID_REQUEST,
          'primaryCount 仅允许 2/3/4（9±3 弹性）', 'M7-api', false));
      }
      return transport(endpoint, {
        model: 'full-model', input: raw,
        n: count, schema_hint: 'gfig-ui/2.0'
      }, key).then(function (reply) {
        try {
          return buildPayload(raw, extractPrimaryTexts(reply, count));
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
