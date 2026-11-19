#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""变异用例 SPEC-008：把 SUT payload 替换为「形状对但意图违例」——断言必须变红。

故意避开 SPEC-001 的字段层判据（长度/版本/非空仍全绿），只破坏意图层：
把 slot='left_alt' 的 cell.is_primary 置 True（违背 §2.3⑤ 每主恰 1 主 + 2 备）。
若 SPEC-008 断言依赖 SUT 自证或只看字段，此变异不会红——故能验出 oracle 独立性。
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import spec_oracle as oracle
import test_golden_intent as t


def apply():
    good = oracle._compliant_fixture()
    good['cells'][0]['is_primary'] = True  # left_alt 误标主 → I8 必红
    t.collect_payloads = lambda: ({'local': good, 'cloud': good}, None)


def verify():
    apply()
    ok, detail = t.test_intent_achievement()
    return (not ok), detail
