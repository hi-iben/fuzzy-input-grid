/**
 * sync-cloudfunction-deps.js — 云函数自包含依赖同步器（S6 部署前置）
 *
 * 问题：miniprogram/cloudfunctions/generate/index.js 用 `../../pages/index/provider.js`
 * 相对路径 require，上传后云端无该路径 → 断链。云函数包 MUST 自包含。
 *
 * 纪律（FESM L-4.1 同源）：真源＝miniprogram/pages/index/{provider,errors,provider-api}.js；
 * 本脚本从真源复制到 cloudfunctions/generate/vendor/，产物由脚本可重建、可校验，
 * NOT 手工维护副本（避免双源漂移）。每次部署前 MUST 跑本脚本并纳入门禁。
 */
'use strict';

const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const ROOT = path.resolve(__dirname, '..');
const SRC = path.join(ROOT, 'miniprogram', 'pages', 'index');
const SRC_ENGINE = path.join(ROOT, 'miniprogram', 'engine');
const DST = path.join(ROOT, 'miniprogram', 'cloudfunctions', 'generate', 'vendor');
// 云端 /var/user/vendor/provider.js 的 require('../../engine/..') 会解析到 /var/engine/
// （函数根上一级，不可能存在）。故引擎同步到 vendor/engine/ 并在副本中把 require
// 重写为 './engine/..'（/var/user/vendor/engine/ ✓）。真源不变，仅副本确定变换。
const DST_ENGINE = path.join(DST, 'engine');
const DEPS = ['provider.js', 'errors.js', 'provider-api.js'];
const ENGINE_DEPS = ['engine.js', 'projector.js', 'selftest.js'];
const ENGINE_REQUIRE_REWRITE = /\.\.\/\.\.\/engine\//g;

function sha256(buf) {
  return crypto.createHash('sha256').update(buf).digest('hex');
}

function main() {
  if (!fs.existsSync(DST)) fs.mkdirSync(DST, { recursive: true });
  const manifest = [];
  DEPS.forEach(function (name) {
    const src = path.join(SRC, name);
    const dst = path.join(DST, name);
    if (!fs.existsSync(src)) {
      throw new Error('SOURCE_MISSING: ' + path.relative(ROOT, src));
    }
    const buf = fs.readFileSync(src);
    // v3.1 机制引擎：副本内 require('../../engine/..') 重写为 './engine/..'（见上方说明）；
    // 真源不变，变换由本脚本确定执行，bundle 闸以「同变换后比对」校验一致性。
    const out = String(buf).replace(ENGINE_REQUIRE_REWRITE, './engine/');
    fs.writeFileSync(dst, out);
    // 回读验证落盘一致（safety-by-design）
    const written = fs.readFileSync(dst);
    if (out !== String(written)) {
      throw new Error('WRITE_MISMATCH: ' + name);
    }
    manifest.push({ file: name, sha256: sha256(Buffer.from(out)), bytes: Buffer.byteLength(out),
                    source_sha256: sha256(buf), rewritten: name === 'provider.js' });
  });
  // 同步机制引擎目录到 vendor/engine/（云函数也完整跑 Step0-3 + B0-B9）
  if (!fs.existsSync(DST_ENGINE)) fs.mkdirSync(DST_ENGINE, { recursive: true });
  ENGINE_DEPS.forEach(function (name) {
    const src = path.join(SRC_ENGINE, name);
    const dst = path.join(DST_ENGINE, name);
    if (!fs.existsSync(src)) throw new Error('SOURCE_MISSING: ' + path.relative(ROOT, src));
    const buf = fs.readFileSync(src);
    fs.writeFileSync(dst, buf);
    if (sha256(buf) !== sha256(fs.readFileSync(dst))) throw new Error('WRITE_MISMATCH: engine/' + name);
    manifest.push({ file: 'engine/' + name, sha256: sha256(buf), bytes: buf.length });
  });
  const out = { synced_at: new Date().toISOString(), source: 'miniprogram/pages/index',
                files: manifest };
  fs.writeFileSync(path.join(DST, 'manifest.json'), JSON.stringify(out, null, 2));
  console.log('[OK] synced ' + manifest.length + ' deps to cloudfunctions/generate/vendor');
  manifest.forEach(function (m) { console.log('  ' + m.file + '  ' + m.sha256.slice(0, 12)); });
  return 0;
}

try {
  process.exit(main());
} catch (e) {
  console.error('[FAIL] ' + (e && e.message || e));
  process.exit(1);
}
