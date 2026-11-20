/**
 * 本地云函数 generate — 入口（T3 §9.1/§9.2）
 *
 * 本地阶段：可由 Node 直接调用 main(event) 验证同契约返回；
 * 云端阶段：依赖自包含于 ./vendor/，由 scripts/sync-cloudfunction-deps.js 从真源同步
 *   （真源＝pages/index/{provider,errors,provider-api}.js，禁手工改 vendor 副本）。
 * 上传前 MUST 跑同步脚本，部署后云端相对 require 不再断链。
 */
'use strict';

// 冷启动诊断：require 包 try-catch，暴露云端加载真实错误（诊断用，修复后还原）
let provider = null, errors = null, loadErr = null;
try {
  provider = require('./vendor/provider.js');
  errors = require('./vendor/errors.js');
} catch (e) {
  loadErr = String((e && e.stack) || e);
}

function _loadDiag() {
  try {
    const fs = require('fs');
    const files = fs.readdirSync(__dirname);
    const vend = fs.readdirSync(__dirname + '/vendor');
    return { dir_ok: true, files: files, vendor: vend, node: process.version };
  } catch (e) {
    return { dir_ok: false, err: String((e && e.stack) || e) };
  }
}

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
  if (loadErr) {
    result = { code: 2, diag: _loadDiag(), error: { message: 'MODULE_LOAD_FAILED', detail: loadErr } };
  } else {
    try {
      const payload = provider.generateLocal(event || {});
      result = { code: 0, payload: payload };
    } catch (e) {
      const fe = errors.fromError(e, 'cloud:generate');
      result = { code: 1, error: fe.toJSON() };
    }
  }
  if (typeof callback === 'function') {
    callback(null, result);
    return;
  }
  return result;
}

module.exports = { main: main };
