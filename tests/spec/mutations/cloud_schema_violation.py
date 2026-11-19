#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""变异用例 SPEC-001：注入云端返回缺 cells 的违规，断言必须变红。

变异不是改产品代码，而是替换断言的数据采集函数为违规 payload，
验证断言本身能识别违规（防「断言是摆设」）。
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import test_local_cloud_schema as t


def apply():
    """注入：本地合规、云端缺 cells/少 schema 字段。"""
    good = {
        'schema_version': 'gfig-ui/2.0',
        'grid': {'primary_count': 3},
        'cells': [{'id': 'P1-primary', 'label': '主', 'full_input': 'x'}] * 9
    }
    bad = {'schema_version': 'gfig-ui/2.0', 'grid': {'primary_count': 3}, 'cells': []}
    t.collect_payloads = lambda: (good, bad, None)


def verify():
    apply()
    ok, detail = t.test_schema()
    return (not ok), detail  # 变异成功 = 断言变红
