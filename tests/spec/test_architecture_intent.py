#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SPEC-009 断言：用规格推演的架构 oracle 验证 SUT 模块依赖是否符合 T2 DAG。

与既有 verify_* 的区别：
  - 既有脚本 require SUT 模块测行为（SUT 自证）；
  - 本断言先 architecture_oracle.self_test() 自证，再提取 SUT 依赖【结构】喂给 oracle 比对
    期望 DAG（来自 T2 §三 / plan §9.1 文档，非从现有 require 反推）。

边界：只判模块间依赖方向，不判模块内部语义/运行时行为/云 payload（各有专属规格）。
collect_dep_graph() 可被 monkeypatch 注入违规依赖图（供变异用例）。
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import architecture_oracle as oracle  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
MINI = os.path.join(ROOT, 'miniprogram')


def collect_dep_graph():
    """提取 miniprogram 下 js 的 require 相对路径（结构事实，非语义）。"""
    graph = {}
    for base, dirs, files in os.walk(MINI):
        dirs[:] = [d for d in dirs if d not in ('vendor', 'node_modules', '.git')]
        for fn in files:
            if not fn.endswith('.js'):
                continue
            p = os.path.join(base, fn)
            rel = os.path.relpath(p, MINI).replace('\\', '/')
            with open(p, encoding='utf-8') as f:
                src = f.read()
            reqs = re.findall(r"require\(['\"](\.[^'\"]+)['\"]\)", src)
            graph[rel] = reqs
    return graph


def test_arch_intent():
    sok, sdetail = oracle.self_test()
    if not sok:
        return False, 'oracle NOT trustworthy: ' + sdetail
    dep = collect_dep_graph()
    ach, ok = oracle.judge(dep)
    detail = 'oracle=%s | sut=%s' % (sdetail, oracle.format_achievements(ach))
    return ok, detail


if __name__ == '__main__':
    ok, detail = test_arch_intent()
    print('SPEC-009 %s %s' % ('PASS' if ok else 'FAIL', detail))
    sys.exit(0 if ok else 1)
