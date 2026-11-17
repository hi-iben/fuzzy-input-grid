/**
 * 本地云函数 generate — 入口（T3 §9.1/§9.2）
 *
 * 本地阶段：可由 Node 直接调用 main(event) 验证同契约返回；
 * 生成逻辑复用 pages/index/provider.js（单一真源，MUST NOT 复制生成器）。
 * 未上传（S6 未授权）；上传前须把被引用的 provider.js/errors.js 随件打包
 * 或改为 npm 依赖，否则云端相对 require 会断——该项属 S6 清单，本轮不处理。
 */
'use strict';

// 同源复用：本地目录结构与仓内一致；S6 打包时保持相对路径或改依赖
const provider = require('../../pages/index/provider.js');
const errors = require('../../pages/index/errors.js');

/**
 * @param {{raw_input:string, primaryCount?:number}} event
 * @returns {{code:number, payload?:object, error?:object}}
 */
function main(event) {
  try {
    const payload = provider.generateLocal(event || {});
    return { code: 0, payload: payload };
  } catch (e) {
    const fe = errors.fromError(e, 'cloud:generate');
    return { code: 1, error: fe.toJSON() };
  }
}

module.exports = { main: main };
