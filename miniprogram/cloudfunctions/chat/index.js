/**
 * chat — AI 会话云函数中转（独立功能域，与九宫格结果页隔离）
 *
 * 通道：@cloudbase/node-sdk app.ai()（鉴权随云开发环境上下文，前端零 key）。
 * 上轮 generate 实证：SCF Nodejs20 Event 型同步 return 被丢弃（RetMsg=null），
 * 故本 handler 同时兼容 callback 回传与 async return 两条路径。
 *
 * 安全：不回显模型 key（本通道根本不持有 key）；日志只记 usage.total_tokens，
 * MUST NOT 记录 prompt 或生成文本（§9.2.1／平台 security-boundaries）。
 */
'use strict';

const ENV_ID = 'prod-yourproject-d1edkf3f389a566';

// 模型组/名候选：cloudbase 组在部分环境 Models 为空，回退 hunyuan-v3。
// 具体以环境 DescribeAIModels 为准；这里按优先级逐个尝试，首个成功即用。
const MODEL_CANDIDATES = [
  { group: 'cloudbase', model: 'deepseek-v4.1-flash' },
  { group: 'cloudbase', model: 'hy3' },
  { group: 'hunyuan-v3', model: 'hy3-preview' },
  { group: 'hunyuan-v3', model: 'hy3' }
];

const MAX_MESSAGES = 30;
const MAX_CONTENT = 4000;

let appInstance = null;
function getApp() {
  if (!appInstance) {
    // eslint-disable-next-line global-require
    const tcb = require('@cloudbase/node-sdk');
    appInstance = tcb.init({ env: ENV_ID });
  }
  return appInstance;
}

function normalizeMessages(raw) {
  if (!Array.isArray(raw) || raw.length === 0) {
    throw Object.assign(new Error('messages 必须为非空数组'), { code: 'INVALID_REQUEST' });
  }
  const msgs = raw.slice(-MAX_MESSAGES).map(function (m) {
    const role = m && m.role;
    const content = m && m.content;
    if ((role !== 'user' && role !== 'assistant' && role !== 'system') ||
        typeof content !== 'string' || !content.trim()) {
      throw Object.assign(new Error('messages 项须含合法 role 与非空 content'),
        { code: 'INVALID_REQUEST' });
    }
    return { role: role, content: content.slice(0, MAX_CONTENT) };
  });
  return msgs;
}

async function callModel(messages) {
  const ai = getApp().ai();
  let lastErr = null;
  for (let i = 0; i < MODEL_CANDIDATES.length; i++) {
    const c = MODEL_CANDIDATES[i];
    try {
      const model = ai.createModel(c.group);
      const result = await model.generateText({ model: c.model, messages: messages });
      if (result && result.usage && result.usage.total_tokens) {
        console.log('[chat] usage.total_tokens=' + result.usage.total_tokens);
      }
      return {
        code: 0,
        reply: extractText(result),
        model_group: c.group,
        model: c.model
      };
    } catch (e) {
      lastErr = e;
      // 只记模型组与错误消息，不记 prompt/生成文本
      console.error('[chat] model failed group=' + c.group +
        ' model=' + c.model + ' msg=' + ((e && e.message) || e));
    }
  }
  throw Object.assign(new Error('无可用 AI 模型（全部候选失败）'),
    { code: 'PROVIDER_UNAVAILABLE', cause: (lastErr && lastErr.message) || null });
}

function extractText(result) {
  if (!result) return '';
  if (typeof result.text === 'string') return result.text;
  if (Array.isArray(result.choices) && result.choices.length) {
    const c = result.choices[0];
    if (c && c.message && typeof c.message.content === 'string') return c.message.content;
    if (c && typeof c.text === 'string') return c.text;
  }
  if (typeof result.content === 'string') return result.content;
  if (typeof result.output === 'string') return result.output;
  return '';
}

function toErrorResult(e) {
  return {
    code: 1,
    error: {
      code: (e && e.code) || 'GENERATION_ERROR',
      message: (e && e.message) || String(e)
    }
  };
}

/**
 * SCF Nodejs Event handler：callback（第三参）优先回传，否则 async return。
 */
async function main(event, context, callback) {
  let result;
  try {
    const ev = event || {};
    const messages = normalizeMessages(ev.messages);
    result = await callModel(messages);
  } catch (e) {
    result = toErrorResult(e);
  }
  if (typeof callback === 'function') {
    callback(null, result);
    return;
  }
  return result;
}

module.exports = { main: main };
