#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""变异用例 SPEC-010：注入"机制偷工减料"（缺 B5 模块 + 缺 Step3）违规，断言必须变红。"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import meal_oracle as oracle
import test_meal_integrity as t


def apply():
    good = oracle._compliant_fixture()
    good['meta']['modules'].remove('B5')  # 机制少跑一个模块
    good['meta']['steps'].remove('Step3')  # 少跑一步
    t.collect_meal = lambda: (good, None)


def verify():
    apply()
    ok, detail = t.test_meal_integrity()
    return (not ok), detail
