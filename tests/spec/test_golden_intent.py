#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SPEC-008 断言：用规格推演的独立 oracle 测现有实现的设计意图达成度。

与 SPEC-001 的区别（正向设计核心）：
  - SPEC-001 只看「字段形状」（长度/版本/非空）——预设字段层 OK；
  - 本规格用 spec_oracle（从 miniprogram-ui-spec §2.1/§2.3 推演，不 require SUT）
    判定「设计意图」（主备一致性、id 规则、PC 切断等 9 条）——覆盖意图层。
  注：此 oracle 是 spec/rule-derived（规格推演规则），非 golden master（冻结 SUT 行为）。

纪律：先 oracle.self_test() 自证 oracle 可靠，再 judge(SUT)；oracle 不可靠直接 FAIL。
collect_payloads() 可被 monkeypatch 注入违规 payload（供变异用例）。
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spec_oracle as oracle  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
PROBE = r'''
const local = require('./miniprogram/pages/index/provider.js').createProvider('local');
const cloud = require('./miniprogram/cloudfunctions/generate/index.js');
Promise.resolve(local.generate({raw_input:'spec-oracle-probe'})).then(function (lp) {
  const cp = cloud.main({raw_input:'spec-oracle-probe'});
  process.stdout.write(JSON.stringify({local:lp, cloud:(cp&&cp.payload)?cp.payload:null}));
}).catch(function(e){ process.stdout.write(JSON.stringify({error:String(e)})); });
'''


def collect_payloads():
    cp = subprocess.run(['node', '-e', PROBE], cwd=ROOT,
                        capture_output=True, text=True, encoding='utf-8')
    if cp.returncode != 0:
        return None, 'node probe failed: ' + cp.stderr
    data = json.loads(cp.stdout.strip())
    if 'error' in data:
        return None, 'probe error: ' + data['error']
    return data, None


def test_intent_achievement():
    sok, sdetail = oracle.self_test()
    if not sok:
        return False, 'oracle NOT trustworthy: ' + sdetail
    data, err = collect_payloads()
    if err:
        return False, err
    local, cloud = data.get('local'), data.get('cloud')
    if not isinstance(local, dict) or not isinstance(cloud, dict):
        return False, 'local/cloud payload missing'
    al, ok_l = oracle.judge(local)
    ac, ok_c = oracle.judge(cloud)
    detail = 'oracle=%s | local=%s | cloud=%s' % (
        sdetail, oracle.format_achievements(al), oracle.format_achievements(ac))
    return (ok_l and ok_c), detail


if __name__ == '__main__':
    ok, detail = test_intent_achievement()
    print('SPEC-008 %s %s' % ('PASS' if ok else 'FAIL', detail))
    sys.exit(0 if ok else 1)
