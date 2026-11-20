#!/usr/bin/env node
/* engine selftest CLI：node miniprogram/engine/selftest.js [--meal <text>] */
'use strict';
const engine = require('./engine.js');
const argv = process.argv.slice(2);
const mealIdx = argv.indexOf('--meal');
if (mealIdx >= 0) {
  const raw = argv[mealIdx + 1] || '做一个用户注册功能';
  const meal = engine.runPipeline({ raw_input: raw });
  process.stdout.write(JSON.stringify(meal, null, 2) + '\n');
  process.exit(0);
}
const r = engine.selftest();
console.log('engine selftest: ' + r.passed + '/' + r.total + ' PASS');
r.results.forEach(([id, ok, detail]) => console.log('  [' + (ok ? 'PASS' : 'FAIL') + '] ' + id + (detail ? ' - ' + detail : '')));
if (!r.ok) { console.error('FAIL: ' + r.failed.join('; ')); process.exit(1); }
console.log('[OK] 全机制判据自证通过');
process.exit(0);
