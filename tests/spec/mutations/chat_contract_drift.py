#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""变异用例 SPEC-006：注入云端返回字段漂移（去掉 reply），断言必须变红。"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import test_chat_contract as t


def apply():
    good_cf = 'code: 0, reply: x, error: { code: 1, message: m }'
    bad_cf = 'code: 0, answer: x, error: { code: 1, message: m }'  # reply -> answer 漂移
    t.collect = lambda: (bad_cf, 'if (r.code === 0) r.reply; r.error.code')


def verify():
    apply()
    ok, detail = t.test_chat_contract()
    return (not ok), detail
