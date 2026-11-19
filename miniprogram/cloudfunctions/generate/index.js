/**
 * 本地云函数 generate — 入口（T3 §9.1/§9.2）
 *
 * 本地阶段：可由 Node 直接调用 main(event) 验证同契约返回；
 * 云端阶段：依赖自包含于 ./vendor/，由 scripts/sync-cloudfunction-deps.js 从真源同步
 *   （真源＝pages/index/{provider,errors,provider-api}.js，禁手工改 vendor 副本）。
 * 上传前 MUST 跑同步脚本，部署后云端相对 require 不再断链。
 */
'use strict';

const provider = require('./vendor/provider.js');
const errors = require('./vendor/errors.js');

/**
 * SCF Nodejs Event handler：本地直调用单参 return；云端运行时传 callback（第三参），
 * 须经 callback 回传，否则同步 return 被 SCF 丢弃（RetMsg=null）。
 * @param {{raw_input:string, primaryCount?:number}} event
 * @param {object=} context
 * @param {function=} callback
 * @returns {{code:number, payload?:object, error?:object}}
 */
function main(event, context, callback) {
  let result;
  try {
    const payload = provider.generateLocal(event || {});
    result = { code: 0, payload: payload };
  } catch (e) {
    const fe = errors.fromError(e, 'cloud:generate');
    result = { code: 1, error: fe.toJSON() };
  }
  if (typeof callback === 'function') {
    callback(null, result);
    return;
  }
  return result;
}

module.exports = { main: main };
