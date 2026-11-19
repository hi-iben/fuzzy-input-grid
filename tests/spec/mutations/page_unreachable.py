#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""变异用例 SPEC-005：注入「注册页无入口」违规，断言必须变红。"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import test_page_reachability as t


def apply():
    # 三页注册，但 linked 为空 -> index/chat 不可达
    t.collect = lambda: (['pages/input/input', 'pages/index/index', 'pages/chat/chat'], set())


def verify():
    apply()
    ok, detail = t.test_all_pages_reachable()
    return (not ok), detail
