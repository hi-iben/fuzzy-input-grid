#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SPEC-010 断言：用 meal_oracle 验证生成机制完整性（五区块+B0-B9+N由评估定）。

与 SPEC-008 的区别：SPEC-008 判载荷形状/意图；SPEC-010 判"机制是否完整执行"。
meal 由 collect_meal() 从 engine.runPipeline 取得（SUT 产物），判定规则在 meal_oracle
（从 skill 真源推演，不 import engine）。collect_meal 可 monkeypatch 供变异注入。
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import meal_oracle as oracle  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
PROBE = r'''
const e = require('./miniprogram/engine/engine.js');
process.stdout.write(JSON.stringify(e.runPipeline({raw_input:'spec-meal-probe'})));
'''


def collect_meal():
    cp = subprocess.run(['node', '-e', PROBE], cwd=ROOT,
                        capture_output=True, text=True, encoding='utf-8')
    if cp.returncode != 0:
        return None, 'node probe failed: ' + cp.stderr
    return json.loads(cp.stdout.strip()), None


def test_meal_integrity():
    sok, sdetail = oracle.self_test()
    if not sok:
        return False, 'oracle NOT trustworthy: ' + sdetail
    meal, err = collect_meal()
    if err:
        return False, err
    ach, ok = oracle.judge(meal, blocked_ok=False)
    detail = 'oracle=%s | sut=%s' % (sdetail, oracle.format_achievements(ach))
    return ok, detail


if __name__ == '__main__':
    ok, detail = test_meal_integrity()
    print('SPEC-010 %s %s' % ('PASS' if ok else 'FAIL', detail))
    sys.exit(0 if ok else 1)
