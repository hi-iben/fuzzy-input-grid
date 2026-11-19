#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""变异用例 SPEC-002：注入跨页数据丢失（consume 返回 null），断言必须变红。"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import test_cross_page_data as t


def apply():
    payload = {'raw_input': 'x', 'cells': [{'full_input': 'x 的方案'}]}
    t.collect_result = lambda: ({'payload': payload, 'got': None, 'second': None}, None)


def verify():
    apply()
    ok, detail = t.test_no_loss_no_mismatch()
    return (not ok), detail
