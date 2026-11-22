#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SPEC-001 断言：本地与云端 generate 返回必须符合 gfig-ui/2.0。

判定独立于缺陷：只看契约形状，不问实现怎么来。
run() -> (bool, detail)；monkeypatch 友好，供变异用例注入违规。
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROBE = r'''
const local = require('./miniprogram/pages/index/provider.js').createProvider('local');
const cloud = require('./miniprogram/cloudfunctions/generate/index.js');
Promise.resolve(local.generate({raw_input:'spec-probe'})).then(function (lp) {
  const cp = cloud.main({raw_input:'spec-probe'});
  process.stdout.write(JSON.stringify({local:lp, cloud:(cp&&cp.payload)?cp.payload:null, code:(cp&&cp.code)}));
}).catch(function(e){ process.stdout.write(JSON.stringify({error:String(e)})); });
'''


def _conforms(payload):
    if not isinstance(payload, dict):
        return False, 'payload not object'
    if payload.get('schema_version') != 'gfig-ui/2.0':
        return False, 'schema_version != gfig-ui/2.0'
    grid = payload.get('grid') or {}
    pc = grid.get('primary_count')
    if not isinstance(pc, int) or not (2 <= pc <= 4):
        return False, 'primary_count not in {2,3,4}: %r' % pc
    cells = payload.get('cells')
    if not isinstance(cells, list) or len(cells) != pc * 3:
        return False, 'cells length != primary_count*3 (%d)' % (pc * 3)
    for c in cells:
        if not isinstance(c, dict):
            return False, 'cell not object'
        for k in ('id', 'label', 'full_input'):
            if not isinstance(c.get(k), str) or not c[k].strip():
                return False, 'cell.%s empty' % k
    return True, 'ok'


def collect_payloads():
    """真实取本地与云端 payload；可被调用方 monkeypatch 注入违规。"""
    cp = subprocess.run(['node', '-e', PROBE],
                        cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
    if cp.returncode != 0:
        return None, None, 'node probe failed: ' + cp.stderr
    data = json.loads(cp.stdout.strip())
    if 'error' in data:
        return None, None, 'probe error: ' + data['error']
    return data.get('local'), data.get('cloud'), None


def test_schema():
    local, cloud, err = collect_payloads()
    if err:
        return False, err
    ok_l, d_l = _conforms(local)
    ok_c, d_c = _conforms(cloud)
    detail = 'local=%s(%s) cloud=%s(%s)' % (
        'PASS' if ok_l else 'FAIL', d_l, 'PASS' if ok_c else 'FAIL', d_c)
    return (ok_l and ok_c), detail


if __name__ == '__main__':
    ok, detail = test_schema()
    print('SPEC-001 %s %s' % ('PASS' if ok else 'FAIL', detail))
    sys.exit(0 if ok else 1)
