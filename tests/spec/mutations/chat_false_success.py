#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""变异用例 SPEC-007：注入「code=0 空 reply 直接成功」违规，断言必须变红。"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import test_chat_no_false_success as t


def apply():
    bad = "if (r.code === 0) { self.setData({ ['messages[i].content']: r.reply || '', loading: false }); }"
    t.collect = lambda: bad


def verify():
    apply()
    ok, detail = t.test_no_false_success()
    return (not ok), detail
