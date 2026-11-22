#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""meal_oracle.py — 生成机制完整性的规格推演 oracle（SPEC-010）。

源头（唯一推演依据，应然真源，非 SUT）：
  C:/Users/ben/.workbuddy/skills/foggy-requirement-disambiguator/
    SKILL.md §三 Step0-3（L39-47）+ 五区块（L49-57）
    SKILL.md §四 9±3（L61-67）+ §六 B0-B9（L129-153）

纪律：本模块只声明"机制应然产物"，MUST NOT import engine.js / 运行时模块；
      meal 由断言脚本 collect_meal() 从 SUT 取来喂给 judge(meal) 比对。
本 oracle 不判什么：不判视觉、不判运行时交互、不判卡片文字质量（另有 spec_oracle）；
      只判"机制是否完整执行并留下可审计痕迹"。
"""
import copy

B_MODULES = ['B0', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B9']
STEPS = ['Step0', 'Step1', 'Step2', 'Step3']
BLOCKS = ['diagnosis', 'grid', 'cells', 'guide', 'fallback', 'risks']


def _m1_schema(meal):
    v = meal.get('schema_version')
    return v == 'meal/1.0', 'schema_version=%r' % v


def _m2_five_blocks(meal):
    missing = [b for b in BLOCKS if b not in meal]
    return (not missing), ('missing blocks: %s' % missing if missing else 'six fields present (five content blocks + grid)')


def _m3_b_modules(meal):
    mods = ((meal.get('meta') or {}).get('modules')) or []
    missing = [b for b in B_MODULES if b not in mods]
    return (not missing), ('missing modules: %s' % missing if missing else 'B0-B9 all executed')


def _m4_steps(meal):
    steps = ((meal.get('meta') or {}).get('steps')) or []
    missing = [s for s in STEPS if s not in steps]
    return (not missing), ('missing steps: %s' % missing if missing else 'Step0-3 all executed')


def _m5_grid_n(meal):
    g = meal.get('grid') or {}
    n, size = g.get('N'), g.get('size')
    cells = meal.get('cells') or []
    ok = n in (2, 3, 4) and size == n * 3 and len(cells) == n * 3
    return ok, 'N=%r size=%r cells=%d (expect N in 2..4, size=cells=N*3)' % (n, size, len(cells))


def _m6_fuzzy_drives_n(meal):
    meta = meal.get('meta') or {}
    fuzzy = meta.get('fuzzy') or {}
    n = (meal.get('grid') or {}).get('N')
    has_fuzzy = 'dims' in fuzzy and 'avg' in fuzzy
    return (has_fuzzy and isinstance(n, int)), ('fuzzy=%s N=%r' % ('present' if has_fuzzy else 'MISSING', n))


def _m7_no_fabrication(meal):
    fr = ((meal.get('meta') or {}).get('factResolution')) or {}
    fabricated = fr.get('fabricated')
    return fabricated is False, 'factResolution.fabricated=%r (MUST be False)' % fabricated


def _m8_no_questions(meal):
    degraded = ((meal.get('meta') or {}).get('degraded')) or {}
    asked = degraded.get('asked')
    nonsensical = 'question' in degraded
    return (asked == 0 and not nonsensical), 'asked=%r question_field=%s' % (asked, nonsensical)


def _m9_cell_ids(meal):
    cells = meal.get('cells') or []
    import re
    bad = [c.get('id') for c in cells
           if not isinstance(c.get('id'), str) or not re.match(r'^C_[A-D][1-3]$', c['id'])]
    return (not bad), ('bad ids: %s' % bad[:3] if bad else 'all C_{row}{col} format')


INTENTS = [
    ('M1', 'skill §三 meal 形状', _m1_schema),
    ('M2', 'skill §三 L49-57 五区块', _m2_five_blocks),
    ('M3', 'skill §六 L129-153 B0-B9 十模块', _m3_b_modules),
    ('M4', 'skill §三 L43-46 Step0-3', _m4_steps),
    ('M5', 'skill §四 L63 9±3=N×3', _m5_grid_n),
    ('M6', 'skill §三 Step1 5维评估定N', _m6_fuzzy_drives_n),
    ('M7', 'skill §六 B3 无观测不编造', _m7_no_fabrication),
    ('M8', 'skill §六 B8 不提问披露假设', _m8_no_questions),
    ('M9', 'skill §四 L63 格位命名 C_{行}{列}', _m9_cell_ids),
]


def judge(meal, blocked_ok=False):
    if meal and meal.get('blocked') and blocked_ok:
        return [(i, c, True, 'blocked (safe)') for i, c, _ in INTENTS], True
    out = []
    for iid, clause, fn in INTENTS:
        try:
            ok, detail = fn(meal or {})
        except Exception as e:  # noqa: BLE001
            ok, detail = False, 'oracle-error:%s:%s' % (type(e).__name__, e)
        out.append((iid, clause, bool(ok), str(detail)))
    return out, all(r[2] for r in out)


def format_achievements(ach):
    return '%d/%d; %s' % (sum(1 for a in ach if a[2]), len(ach),
                          ' | '.join('%s=%s' % (a[0], 'PASS' if a[2] else 'FAIL(%s)' % a[3]) for a in ach))


def _compliant_fixture():
    """从 skill 真源推演的合规 meal（不读 SUT）。"""
    n = 3
    cells = [{'id': 'C_' + 'ABC'[p] + str(c + 1), 'row': 'ABC'[p], 'col': c + 1,
              'row_label': 'R' + str(p), 'col_label': 'S' + str(c),
              'full_input': '成品指令 ' + str(p) + '-' + str(c), 'is_primary': c == 1}
             for p in range(n) for c in range(3)]
    return {
        'schema_version': 'meal/1.0', 'blocked': False, 'raw_input': 'fixture',
        'diagnosis': 'D', 'grid': {'N': n, 'size': n * 3, 'rows': ['r1', 'r2', 'r3'], 'cols': ['c1', 'c2', 'c3']},
        'cells': cells, 'guide': 'G', 'fallback': [], 'risks': [],
        'meta': {'fuzzy': {'dims': {}, 'avg': 3}, 'modules': list(B_MODULES), 'steps': list(STEPS),
                 'factResolution': {'status': 'resolved', 'fabricated': False},
                 'degraded': {'asked': 0}}
    }


def self_test():
    good = _compliant_fixture()
    ach, ok = judge(good)
    if not ok:
        return False, 'compliant fixture not all-green: ' + format_achievements(ach)
    negatives = [
        ('M2', lambda m: m.pop('guide')),
        ('M3', lambda m: m['meta']['modules'].remove('B5')),
        ('M4', lambda m: m['meta']['steps'].pop()),
        ('M5', lambda m: m['grid'].__setitem__('N', 9)),
        ('M7', lambda m: m['meta']['factResolution'].__setitem__('fabricated', True)),
    ]
    for iid, mutate in negatives:
        bad = copy.deepcopy(good)
        mutate(bad)
        _, ok_bad = judge(bad)
        if ok_bad:
            return False, 'negative for %s not caught' % iid
    return True, 'compliant all-green(9/9) + %d negatives red' % len(negatives)


if __name__ == '__main__':
    ok, detail = self_test()
    print('meal-oracle self_test %s %s' % ('PASS' if ok else 'FAIL', detail))
    raise SystemExit(0 if ok else 1)
