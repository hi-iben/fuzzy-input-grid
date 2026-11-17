/**
 * errors.js — 类型化错误对象（T3 §9.2）
 *
 * 统一 { code, message, module, retryable } 形状；页面按 code 分支处理，
 * MUST NOT 用字符串匹配判定错误类型。所有运行时模块共用本文件，
 * 禁止各模块自定义同类错误码（防重复定义、防语义漂移）。
 */
'use strict';

const CODES = Object.freeze({
  INVALID_MODE: 'INVALID_MODE',
  DATA_SOURCE_ERROR: 'DATA_SOURCE_ERROR',
  TIMEOUT: 'TIMEOUT',
  INVALID_REQUEST: 'INVALID_REQUEST',
  GENERATION_ERROR: 'GENERATION_ERROR',
  PROVIDER_UNAVAILABLE: 'PROVIDER_UNAVAILABLE',
  SCHEMA_VERSION_MISMATCH: 'SCHEMA_VERSION_MISMATCH',
  UNKNOWN: 'UNKNOWN'
});

class FigError extends Error {
  constructor(code, message, moduleName, retryable) {
    super(message);
    this.name = 'FigError';
    this.code = code;
    this.module = moduleName || 'unknown';
    this.retryable = Boolean(retryable);
  }

  toJSON() {
    return {
      code: this.code,
      message: this.message,
      module: this.module,
      retryable: this.retryable
    };
  }
}

function make(code, message, moduleName, retryable) {
  return new FigError(code, message, moduleName, retryable);
}

function fromError(err, moduleName) {
  if (err instanceof FigError) return err;
  const msg = (err && err.message) ? String(err.message) : String(err);
  return new FigError(CODES.UNKNOWN, msg, moduleName || 'unknown', false);
}

function isFigError(x) {
  return x instanceof FigError;
}

module.exports = {
  CODES: CODES,
  FigError: FigError,
  make: make,
  fromError: fromError,
  isFigError: isFigError
};
