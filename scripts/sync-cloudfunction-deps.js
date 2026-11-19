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
const DST = path.join(ROOT, 'miniprogram', 'cloudfunctions', 'generate', 'vendor');
const DEPS = ['provider.js', 'errors.js', 'provider-api.js'];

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
    fs.writeFileSync(dst, buf);
    // 回读验证落盘一致（safety-by-design）
    const written = fs.readFileSync(dst);
    if (sha256(buf) !== sha256(written)) {
      throw new Error('WRITE_MISMATCH: ' + name);
    }
    manifest.push({ file: name, sha256: sha256(buf), bytes: buf.length });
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
