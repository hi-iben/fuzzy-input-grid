/**
 * generate.js — M6 生成适配（T3 §9.2）
 *
 * 职责：把请求交给 M7 provider，返回 gfig-ui/2.0 payload；
 * MUST NOT 复制 schema、MUST NOT 自行校验字段（校验归 M3）。
 * provider 不可用即上抛类型化错误，不静默换源、不伪造内容。
 */
'use strict';

const errors = require('./errors.js');
const provider = require('./provider.js');

/** @param {{raw_input:string, primaryCount?:number, providerKind?:string}} request */
function generate(request) {
  let kind = (request && request.providerKind) || 'local';
  let p;
  try {
    p = provider.createProvider(kind);
  } catch (e) {
    throw errors.fromError(e, 'M6');
  }
  try {
    return p.generate(request);
  } catch (e) {
    if (errors.isFigError(e)) throw e;
    throw errors.make(errors.CODES.GENERATION_ERROR,
      (e && e.message) ? String(e.message) : String(e), 'M6', true);
  }
}

module.exports = { generate: generate };
