#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""变异用例 SPEC-003：注入「生成态回退样例」违规，断言必须变红。"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import test_default_state as t


def apply():
    # 注入：payload.raw_input 被替换成样例的周报文案，generated_at 是样例时间戳
    t.collect_result = lambda: ({
        'raw': 'spec-default-state-probe',
        'payload': {
            'raw_input': '帮我整理一套可复用的周报协作流程',
            'generated_at': '2026-11-12T10:00:00+08:00',
            'cells': [{'full_input': '帮我整理一套可复用的周报协作流程 …'}]
        },
        'sampleRaw': '帮我整理一套可复用的周报协作流程'
    }, None)


def verify():
    apply()
    ok, detail = t.test_generated_not_sample()
    return (not ok), detail
