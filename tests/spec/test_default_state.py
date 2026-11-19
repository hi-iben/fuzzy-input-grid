#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SPEC-003 断言：用户输入生成后的默认结果态不得是样例。

边界：只约束「从输入页 submitted 进入」的状态迁移；直接访问 index
（mode=sample）是架构真源 T1 允许的展示路径，不在射程。
不变量：submitted(raw) => rendered.raw_input == raw AND generated_at != sample。
run() -> (bool, detail)；collect_result() 可被 monkeypatch 注入违规。
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROBE = r'''
const ds = require('./miniprogram/pages/index/data-source.js');
const sample = require('./miniprogram/pages/index/sample.js');
const raw = 'spec-default-state-probe';
ds.load({mode:'generated', raw_input:raw}).then(function (p) {
  process.stdout.write(JSON.stringify({raw:raw, payload:p,
    sampleRaw:(sample&&sample.raw_input)||null}));
}).catch(function(e){ process.stdout.write(JSON.stringify({error:String(e)})); });
'''


def collect_result():
    cp = subprocess.run(['node', '-e', PROBE], cwd=ROOT,
                        capture_output=True, text=True, encoding='utf-8')
    if cp.returncode != 0:
        return None, 'node probe failed: ' + cp.stderr
    return json.loads(cp.stdout.strip()), None


def test_generated_not_sample():
    data, err = collect_result()
    if err:
        return False, err
    if 'error' in data:
        return False, 'probe error: ' + data['error']
    raw, p, sample_raw = data.get('raw'), data.get('payload'), data.get('sampleRaw')
    if not isinstance(p, dict):
        return False, 'generated payload not object'
    if p.get('raw_input') != raw:
        return False, 'raw_input != submitted raw (got %r)' % p.get('raw_input')
    if p.get('generated_at') == sample_raw or p.get('generated_at') == '2026-11-12T10:00:00+08:00':
        return False, 'generated_at is sample timestamp'
    if str(p.get('generated_at', '')).startswith('local-deterministic') is False and \
       'api' not in str(p.get('generated_at', '')):
        return False, 'generated_at not from generated provider'
    cells = p.get('cells') or []
    if not cells or raw not in (cells[0].get('full_input') or ''):
        return False, 'cells not derived from submitted raw'
    return True, 'raw_input matches + generated_at non-sample + cells derived'


if __name__ == '__main__':
    ok, detail = test_generated_not_sample()
    print('SPEC-003 %s %s' % ('PASS' if ok else 'FAIL', detail))
    sys.exit(0 if ok else 1)
