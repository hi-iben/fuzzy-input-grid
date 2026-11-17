/**
 * data-source.js — M5 数据源适配（T3 §9.2）
 *
 * UI 只调 M5；M5 决定样例 / 本地生成，M1 不越层直调 M6/M7。
 * 禁止静默回退样例：仅显式 mode:'sample' 返回本地样例；
 * generated 模式失败一律上抛，不替换成样例。
 */
'use strict';

const errors = require('./errors.js');
const generate = require('./generate.js');
const sample = require('./sample.js');

const MODES = Object.freeze(['sample', 'generated']);

/**
 * @param {{mode:string, raw_input?:string, primaryCount?:number,
 *          providerKind?:string, timeoutMs?:number}} options
 * @returns {Promise<object>} gfig-ui/2.0 payload
 */
function load(options) {
  const opts = options || {};
  const mode = opts.mode;
  if (MODES.indexOf(mode) < 0) {
    return Promise.reject(errors.make(errors.CODES.INVALID_MODE,
      'mode 必须为 sample 或 generated，实际：' + String(mode), 'M5', false));
  }
  if (mode === 'sample') {
    // 显式测试模式：样例是契约内合法 payload，仍由 M3 校验后才渲染
    return Promise.resolve(JSON.parse(JSON.stringify(sample)));
  }
  if (typeof opts.raw_input !== 'string' || !opts.raw_input.trim()) {
    return Promise.reject(errors.make(errors.CODES.INVALID_REQUEST,
      'generated 模式需提供非空 raw_input', 'M5', false));
  }
  let result;
  try {
    result = generate.generate({
      raw_input: opts.raw_input,
      primaryCount: opts.primaryCount,
      providerKind: opts.providerKind || 'local'
    });
  } catch (e) {
    return Promise.reject(errors.fromError(e, 'M5'));
  }
  return Promise.resolve(result);
}

module.exports = { load: load, MODES: MODES };
