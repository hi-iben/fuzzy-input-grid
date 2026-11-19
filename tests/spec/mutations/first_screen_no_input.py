#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""变异用例 SPEC-004：注入「首屏是纯展示结果页」违规，断言必须变红。"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import test_first_screen_input as t


def apply():
    # 注入：首屏回退到 index 结果页（无 textarea/input）
    t.first_page = lambda: 'pages/index/index'


def verify():
    apply()
    ok, detail = t.test_first_screen_editable()
    return (not ok), detail
