#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SPEC-002 断言：跨页数据不得丢失或错配。

不变量：consume(emit(p)) 深相等 p；consume() 二次为 null；
payload.raw_input 与每个 cell.full_input 同源（不得错配到他次输入）。
run() -> (bool, detail)；collect_result() 可被 monkeypatch 注入违规。
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROBE = r'''
const flow = require('./miniprogram/pages/index/flow.js');
const p = {schema_version:'gfig-ui/2.0', raw_input:'cross-page-spec', generated_at:'api-live',
  grid:{primary_count:3, slots:['left_alt','primary','right_alt']},
  cells:[{id:'P1-primary',full_input:'cross-page-spec 的完整方案文本'}]};
flow.consumeGenerated();  // 清场
flow.emitGenerated(p);
const got = flow.consumeGenerated();
const second = flow.consumeGenerated();
process.stdout.write(JSON.stringify({payload:p, got:got, second:second}));
'''


def collect_result():
    cp = subprocess.run(['node', '-e', PROBE], cwd=ROOT,
                        capture_output=True, text=True, encoding='utf-8')
    if cp.returncode != 0:
        return None, 'node probe failed: ' + cp.stderr
    return json.loads(cp.stdout.strip()), None


def _mismatch(payload, got):
    """深相等 + 语义一致：raw_input 出现在每个 cell.full_input。"""
    if got != payload:
        return 'payload not deep-equal'
    raw = payload.get('raw_input') if isinstance(payload, dict) else None
    cells = payload.get('cells') if isinstance(payload, dict) else None
    if not raw or not isinstance(cells, list) or not cells:
        return 'payload shape invalid'
    for c in cells:
        if raw not in (c.get('full_input') or ''):
            return 'cell.full_input does not contain raw_input (mismatch)'
    return None


def test_no_loss_no_mismatch():
    data, err = collect_result()
    if err:
        return False, err
    p, got, second = data.get('payload'), data.get('got'), data.get('second')
    if got is None:
        return False, 'payload lost (consume returned null)'
    mismatch = _mismatch(p, got)
    if mismatch:
        return False, mismatch
    if second is not None:
        return False, 'consume not one-shot (second call non-null)'
    return True, 'deep-equal + one-shot + raw_input consistent'


if __name__ == '__main__':
    ok, detail = test_no_loss_no_mismatch()
    print('SPEC-002 %s %s' % ('PASS' if ok else 'FAIL', detail))
    sys.exit(0 if ok else 1)
