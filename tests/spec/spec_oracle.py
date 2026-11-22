#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""spec_oracle.py — 形态② `gfig-ui/2.0` 正向设计测试实例（规格推演的独立规则预言）。

源头（唯一推演依据）：docs/design/miniprogram-ui-spec.md
  - §2.1 字段契约（L272-291）
  - §2.3 六条不变量（L325-327）
  - §五 手势边界（L376-393，仅取与数据一致性相关项）

设计纪律（不可违反）：
  1. 本模块只声明「应然」，绝不在运行时 import / require miniprogram/ 下任何 SUT 模块；
  2. 所有期望值从规格条款推演，不从现有实现反推（违此即复辟循环论证）；
  3. 自证先行：self_test() 必须以合规 fixture 全绿 + 违规负例必红，未自证不得用于测 SUT。

本 oracle 不判什么（边界声明，IMP-10）：
  - 不判视觉层（颜色/字号/圆角）；
  - 不判运行时手势交互与设备侧行为；
  - 不判云端传输 / API key 注入 / chat 功能域；
  - 只判 `gfig-ui/2.0` 载荷的字段契约与六条不变量所承载的「设计意图」。

用法：
  judge(payload)            -> (achievements, overall_ok)
  achievements: [(intent_id, source_clause, ok, detail), ...]
  self_test()               -> (ok, detail)      # 测试实例自证
  format_achievements(...)  -> str               # 紧凑达成度矩阵
"""
import copy

SCHEMA = 'gfig-ui/2.0'
PRIMARY_COUNT_MIN = 2   # v2.0.0 9±3 弹性：2/3/4 主 → 6/9/12 卡
PRIMARY_COUNT_MAX = 4
SLOTS = ['left_alt', 'primary', 'right_alt']
SLOT_NAMES = {'primary': '主结果', 'left_alt': '备选左', 'right_alt': '备选右'}

# §2.1 L291 与 PC 端切断的禁用字段（形态② MUST NOT 出现）
PC_BANNED = (
    'RAW_INPUT', 'DIAGNOSIS_TEXT', 'FUZZY_LEVEL', 'FUZZY_CLASS',
    'GUIDE_TABLE', 'DEFAULT_CELL', 'RISK_', 'FALLBACK_',
)


def _i1(payload):
    v = payload.get('schema_version')
    return v == SCHEMA, 'schema_version=%r' % v


def _i2(payload):
    g = payload.get('grid') or {}
    v = g.get('primary_count')
    ok = isinstance(v, int) and PRIMARY_COUNT_MIN <= v <= PRIMARY_COUNT_MAX
    return ok, 'primary_count=%r (expect 2..4)' % v


def _i3(payload):
    g = payload.get('grid') or {}
    v = g.get('slots')
    return v == SLOTS, 'grid.slots=%r' % v


def _i4(payload):
    g = payload.get('grid') or {}
    pc = g.get('primary_count') if isinstance(g.get('primary_count'), int) else 0
    cells = payload.get('cells')
    n = len(cells) if isinstance(cells, list) else -1
    return n == pc * 3, 'cells.length=%d (expect primary_count*3=%d)' % (n, pc * 3)


def _i5(payload):
    cells = payload.get('cells') or []
    bad = []
    for i, c in enumerate(cells):
        fi = c.get('full_input')
        ck = c.get('content_kind')
        if not isinstance(fi, str) or not fi.strip():
            bad.append('cell[%d].full_input empty' % i)
        if ck != 'full_input':
            bad.append('cell[%d].content_kind=%r' % (i, ck))
    return (not bad), ('; '.join(bad[:3]) if bad else 'all full_input non-empty & content_kind=full_input')


def _i6(payload):
    cells = payload.get('cells') or []
    ids = [c.get('id') for c in cells]
    if len(ids) != len(set(ids)):
        return False, 'duplicate cell id'
    bad = []
    for c in cells:
        pid = c.get('primary_index')
        slot = c.get('slot')
        expect = 'P%s-%s' % (pid + 1 if isinstance(pid, int) else '?', slot)
        if c.get('id') != expect:
            bad.append('%r!=%r' % (c.get('id'), expect))
    return (not bad), ('; '.join(bad[:3]) if bad else 'ids unique & match P{p}-{slot}')


def _i7(payload):
    g = payload.get('grid') or {}
    slots = g.get('slots') or SLOTS
    cells = payload.get('cells') or []
    bad = []
    for i, c in enumerate(cells):
        pid, slot, si, ip = (c.get('primary_index'), c.get('slot'),
                             c.get('slot_index'), c.get('is_primary'))
        if not isinstance(pid, int) or not (0 <= pid < PRIMARY_COUNT_MAX):
            bad.append('cell[%d].primary_index=%r out of range' % (i, pid))
        if slot not in slots:
            bad.append('cell[%d].slot=%r not in grid.slots' % (i, slot))
        elif si != slots.index(slot):
            bad.append('cell[%d].slot_index=%r != slots.index(%r)=%d' % (i, si, slot, slots.index(slot)))
        if ip is not (slot == 'primary'):
            bad.append('cell[%d].is_primary=%r != (slot==primary)' % (i, ip))
    return (not bad), ('; '.join(bad[:3]) if bad else 'primary_index/slot_index/is_primary consistent')


def _i8(payload):
    cells = payload.get('cells') or []
    counts = {}
    for c in cells:
        if c.get('is_primary') is True:
            pid = c.get('primary_index')
            counts[pid] = counts.get(pid, 0) + 1
    g = payload.get('grid') or {}
    pc = g.get('primary_count') if isinstance(g.get('primary_count'), int) else 3
    bad = []
    for p in range(pc):
        if counts.get(p, 0) != 1:
            bad.append('P%d has %d primaries (expect 1)' % (p + 1, counts.get(p, 0)))
    n_primary = sum(1 for c in cells if c.get('is_primary') is True)
    n_alt = len(cells) - n_primary
    if (n_primary, n_alt) != (pc, pc * 2):
        bad.append('primary/alt=%d/%d (expect %d/%d)' % (n_primary, n_alt, pc, pc * 2))
    return (not bad), ('; '.join(bad[:3]) if bad else 'each primary has 1 primary + 2 alts; total %d/%d' % (pc, pc * 2))


def _i9(payload):
    hits = []
    def scan(obj, path):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if any(k.startswith(b) for b in PC_BANNED):
                    hits.append('%s.%s' % (path, k))
                scan(v, path + '.' + str(k))
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                scan(v, '%s[%d]' % (path, i))
    scan(payload, '$')
    return (not hits), ('banned PC fields: ' + ', '.join(hits[:3]) if hits else 'no PC-banned fields')


# (id, 规格条款, 判定函数) —— 全部从规格 §2.1/§2.3 推演
INTENTS = [
    ('I1', '§2.1 schema_version', _i1),
    ('I2', '§2.1 grid.primary_count', _i2),
    ('I3', '§2.1 grid.slots', _i3),
    ('I4', '§2.1 cells.length=primary_count*3', _i4),
    ('I5', '§2.3① full_input 非空 + §2.1 content_kind', _i5),
    ('I6', '§2.1 cells[].id 唯一且 P{p}-{slot}', _i6),
    ('I7', '§2.1 primary_index/slot_index/is_primary 一致', _i7),
    ('I8', '§2.3⑤ 每主 1 主位 + 2 备位（N主2N备，N=2/3/4）', _i8),
    ('I9', '§2.1 与 PC 端切断（MUST NOT 混用字段）', _i9),
]


def judge(payload):
    """用规格推演的意图判定载荷；返回 (achievements, overall_ok)。"""
    achievements = []
    for iid, clause, fn in INTENTS:
        try:
            ok, detail = fn(payload)
        except Exception as e:  # noqa: BLE001 — oracle 自身异常必须显式失败
            ok, detail = False, 'oracle-error:%s:%s' % (type(e).__name__, e)
        achievements.append((iid, clause, bool(ok), str(detail)))
    return achievements, all(a[2] for a in achievements)


def format_achievements(achievements):
    parts = ['%s=%s' % (a[0], 'PASS' if a[2] else 'FAIL(%s)' % a[3]) for a in achievements]
    return '%d/%d; %s' % (sum(1 for a in achievements if a[2]), len(achievements), ' | '.join(parts))


def _compliant_fixture():
    """从规格 §2.2 样例格式推演的 9 卡合规 fixture（不读 SUT）。"""
    cells = []
    for p in range(3):  # 合规 fixture 用默认 9 卡（3 主）
        for si, slot in enumerate(SLOTS):
            cells.append({
                'id': 'P%d-%s' % (p + 1, slot),
                'primary_index': p,
                'slot': slot,
                'slot_index': si,
                'is_primary': (slot == 'primary'),
                'label': 'P%d · %s' % (p + 1, SLOT_NAMES[slot]),
                'content_kind': 'full_input',
                'full_input': '规格推演的完整输入全文 P%d %s' % (p + 1, SLOT_NAMES[slot]),
            })
    return {
        'schema_version': SCHEMA,
        'raw_input': 'spec-oracle-probe',
        'generated_at': '2026-11-20T00:00:00+08:00',
        'grid': {'primary_count': 3, 'slots': list(SLOTS)},
        'cells': cells,
    }


def self_test():
    """测试实例自证：合规 fixture 必全绿 + 6 类违规负例必红。"""
    good = _compliant_fixture()
    ach, ok = judge(good)
    if not ok:
        return False, 'compliant fixture not all-green: ' + format_achievements(ach)

    negatives = [
        ('I1', lambda p: p.__setitem__('schema_version', 'pc-ui/2.0')),
        ('I2', lambda p: p['grid'].__setitem__('primary_count', 5)),  # 超 {2,3,4} 域
        ('I4', lambda p: p.__setitem__('cells', p['cells'][:-1])),
        ('I5', lambda p: p['cells'][0].__setitem__('full_input', '')),
        ('I6', lambda p: p['cells'][1].__setitem__('id', p['cells'][0]['id'])),
        ('I7', lambda p: p['cells'][0].__setitem__('slot_index', 2)),
        ('I8', lambda p: p['cells'][0].__setitem__('is_primary', True)),
    ]
    for iid, mutate in negatives:
        bad = copy.deepcopy(good)
        mutate(bad)
        _, ok_bad = judge(bad)
        if ok_bad:
            return False, 'negative for %s not caught (oracle too weak)' % iid
    return True, 'compliant all-green(9/9) + %d negatives red' % len(negatives)


if __name__ == '__main__':
    ok, detail = self_test()
    print('spec-oracle self_test %s %s' % ('PASS' if ok else 'FAIL', detail))
    raise SystemExit(0 if ok else 1)
