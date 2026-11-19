#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""变异用例 SPEC-009：注入"UI 越层直接调 M6"+"云函数回指 pages"两类违规，断言必须变红。"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import architecture_oracle as oracle
import test_architecture_intent as t


def apply():
    good = oracle._compliant_fixture()
    good['pages/index/index.js'].append('./generate.js')  # M1 -> M6 越层
    t.collect_dep_graph = lambda: good


def verify():
    apply()
    ok, detail = t.test_arch_intent()
    return (not ok), detail
