#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""architecture_oracle.py — 形态②模块依赖/架构意图的规格推演 oracle。

源头（唯一推演依据，均为应然真源，非 SUT）：
  - docs/design/form2-module-organization.md §三 依赖 DAG（L47-58）与 §六 禁止共享（L99-106）
  - docs/design/form2-ui-implementation-plan.md §9.1 物理落点映射（L286-299）

设计纪律：
  - 本模块只声明「应然 DAG/禁止边」，MUST NOT require/import miniprogram/ 下任何 SUT；
  - 期望边集从 T2/plan 文档推演，不从现有 require 图反推；
  - 测试脚本单独提取 SUT 依赖图，喂给 judge(dep_graph) 比对结构关系。

本 oracle 不判什么（边界声明）：
  - 不判模块内部实现语义、不判运行时行为、不判云函数 payload（另有 spec_oracle）；
  - 只判「模块间依赖方向是否符合 T2 DAG 与禁止边」。

依赖图格式：{文件路径: [require 的相对路径, ...]}，路径 POSIX 风格、相对 miniprogram/。
"""
import copy

# 从 plan §9.1（L290-299）推演的逻辑模块→物理落点映射（非我自建）
FILE_TO_MODULE = {
    'pages/index/index.js': 'M1',
    'pages/index/gesture.js': 'M2',
    'pages/index/normalize.js': 'M3',
    'pages/index/selection.js': 'M4',
    'pages/index/data-source.js': 'M5',
    'pages/index/generate.js': 'M6',
    'pages/index/provider.js': 'M7',
    'pages/index/errors.js': 'ERR',
    'cloudfunctions/generate/index.js': 'CLOUD',
    'pages/chat/chat.js': 'CHAT',
}

# 从 T2 §三 DAG（L50-57）推演的允许边（模块级）。ERR 为公共错误语义，任何模块可依赖。
ALLOWED_MODULE_EDGES = {
    ('M1', 'M2'), ('M1', 'M3'), ('M1', 'M4'), ('M1', 'M5'), ('M1', 'ERR'),
    ('M1', 'FLOW'), ('M5', 'M6'), ('M5', 'ERR'), ('M5', 'SAMPLE'),
    ('M6', 'M7'), ('M6', 'ERR'),
    ('M7', 'ERR'), ('M7', 'API'),
    # v3 机制引擎（2026-11-20）：M7 调 engine 完整跑 Step0-3，projector 投影 9±3 卡
    ('M7', 'ENGINE.JS'), ('M7', 'PROJECTOR.JS'),
    ('API', 'ERR'),
    ('CLOUD', 'VENDOR'),
    ('INPUT', 'M5'), ('INPUT', 'ERR'), ('INPUT', 'FLOW'),
    ('CHAT',),
}

# 从 T2 §三规则推演的禁止边（明确写出，供负例与诊断）
# - UI 不越层（L64）：M1 MUST NOT 直接调 M6/M7
# - 契约不回写（L65）：任何模块不定义 C1（本图不涉及 C1 文件，略）
# - 数据单向（L95）：M5→M6→M3→M1，M2 只改索引、M4 只读

def _resolve(require_path):
    """把 require 相对路径解析为模块 ID（从 plan §9.1 映射）。

    from_file::require_path -> 先解析为相对 miniprogram/ 的规范路径，再查映射。
    """
    raw = require_path.replace('\\', '/')
    if '::' in raw:
        from_file, req = raw.split('::', 1)
        base = from_file.rsplit('/', 1)[0] if '/' in from_file else ''
        if req.startswith('./'):
            target = base + '/' + req[2:]
        elif req.startswith('../'):
            parts = base.split('/')
            t = req
            while t.startswith('../'):
                t = t[3:]
                if parts:
                    parts.pop()
            target = '/'.join(parts + [t])
        else:
            target = req
    else:
        target = req = raw
    # 规范化路径中的 ./ 与 // 段
    segs = []
    for seg in target.split('/'):
        if seg in ('', '.'):
            continue
        segs.append(seg)
    target = '/'.join(segs)
    if target in FILE_TO_MODULE:
        return FILE_TO_MODULE[target]
    if '/vendor/' in '/' + target:
        return 'VENDOR'
    leaf = target.rsplit('/', 1)[-1]
    return {'flow.js': 'FLOW', 'sample.js': 'SAMPLE', 'provider-api.js': 'API',
            'errors.js': 'ERR', 'provider.js': 'M7', 'generate.js': 'M6',
            'data-source.js': 'M5'}.get(leaf, leaf.upper())


def _build_module_edges(dep_graph):
    edges = set()
    for f, reqs in dep_graph.items():
        norm = f.replace('\\', '/')
        if norm not in FILE_TO_MODULE:
            continue
        src = FILE_TO_MODULE[norm]
        for r in reqs:
            edges.add((src, _resolve(norm + '::' + r)))
    return edges


def _a1_no_cycle(dep_graph):
    """T2 §三『无环』：模块级依赖 DAG 不得成环。"""
    edges = _build_module_edges(dep_graph)
    # 拓扑排序检测环
    nodes = set()
    for a, b in edges:
        nodes.add(a); nodes.add(b)
    indeg = {n: 0 for n in nodes}
    for _, b in edges:
        indeg[b] += 1
    queue = [n for n, d in indeg.items() if d == 0]
    seen = 0
    while queue:
        n = queue.pop(); seen += 1
        for a, b in edges:
            if a == n:
                indeg[b] -= 1
                if indeg[b] == 0:
                    queue.append(b)
    ok = seen == len(nodes)
    return ok, 'module_edges=%d nodes=%d cycle=%s' % (len(edges), len(nodes), not ok)


def _a2_no_ui_leap(dep_graph):
    """T2 §三 L64『UI 不越层』：M1 不直接依赖 M6/M7。"""
    edges = _build_module_edges(dep_graph)
    bad = sorted(b for a, b in edges if a == 'M1' and b in ('M6', 'M7'))
    return (not bad), ('M1->%s forbidden' % bad if bad else 'no M1->M6/M7 edge')


def _a3_data_flow_direction(dep_graph):
    """T2 §五 数据流单向：M5→M6→M7 存在，且无 M6→M5/M7→M6 反向写回。"""
    edges = _build_module_edges(dep_graph)
    fwd = ('M5', 'M6') in edges and ('M6', 'M7') in edges
    back = sorted((a, b) for a, b in edges if (a, b) in {('M6', 'M5'), ('M7', 'M6'), ('M3', 'M5')})
    ok = fwd and not back
    return ok, 'forward(M5->M6->M7)=%s back=%s' % (fwd, back)


def _a4_allowed_edges_only(dep_graph):
    """T2 §三 DAG：所有模块边必须在允许集内（ PLAN §9.1 映射下）。"""
    edges = _build_module_edges(dep_graph)
    bad = sorted('%s->%s' % e for e in edges if e not in ALLOWED_MODULE_EDGES)
    return (not bad), ('unexpected: ' + ','.join(bad[:4]) if bad else 'all edges in allowed set')


def _a5_cloud_selfcontained(dep_graph):
    """plan §9.1『云函数自包含』：CLOUD 只依赖 vendor/，不回指 pages/。"""
    for f, reqs in dep_graph.items():
        if f.replace('\\', '/') == 'cloudfunctions/generate/index.js':
            bad = [r for r in reqs if 'pages/' in r or '../' in r]
            return (not bad), ('cloud back-ref: ' + ','.join(bad) if bad else 'cloud only vendor deps')
    return False, 'cloud function file not in dep_graph'


INTENTS = [
    ('A1', 'T2 §三 L63 依赖无环', _a1_no_cycle),
    ('A2', 'T2 §三 L64 UI 不越层', _a2_no_ui_leap),
    ('A3', 'T2 §五 L95 数据流单向', _a3_data_flow_direction),
    ('A4', 'T2 §三 L50-57 允许边集', _a4_allowed_edges_only),
    ('A5', 'plan §9.1 云函数自包含', _a5_cloud_selfcontained),
]


def judge(dep_graph):
    out = []
    for iid, clause, fn in INTENTS:
        try:
            ok, detail = fn(dep_graph)
        except Exception as e:  # noqa: BLE001 — fail-loud
            ok, detail = False, 'oracle-error:%s:%s' % (type(e).__name__, e)
        out.append((iid, clause, bool(ok), str(detail)))
    return out, all(a[2] for a in out)


def format_achievements(ach):
    return '%d/%d; %s' % (sum(1 for a in ach if a[2]), len(ach),
                          ' | '.join('%s=%s' % (a[0], 'PASS' if a[2] else 'FAIL(%s)' % a[3]) for a in ach))


def _compliant_fixture():
    """从 T2 DAG + plan §9.1 推演的合规依赖图（不读 SUT）。"""
    return {
        'pages/index/index.js': ['./normalize.js', './gesture.js', './selection.js',
                                 './data-source.js', './errors.js', './flow.js'],
        'pages/index/data-source.js': ['./errors.js', './generate.js', './sample.js'],
        'pages/index/generate.js': ['./errors.js', './provider.js'],
        'pages/index/provider.js': ['./errors.js', './provider-api.js'],
        'pages/index/provider-api.js': ['./errors.js'],
        'cloudfunctions/generate/index.js': ['./vendor/provider.js', './vendor/errors.js'],
    }


def self_test():
    good = _compliant_fixture()
    _, ok = judge(good)
    if not ok:
        return False, 'compliant fixture not all-green: ' + format_achievements(judge(good)[0])
    negatives = [
        ('A2', lambda g: g['pages/index/index.js'].append('./generate.js')),
        ('A3', lambda g: g['pages/index/generate.js'].append('./data-source.js')),
        ('A5', lambda g: g['cloudfunctions/generate/index.js'].append('../../pages/index/provider.js')),
    ]
    for iid, mutate in negatives:
        bad = copy.deepcopy(good)
        mutate(bad)
        _, ok_bad = judge(bad)
        if ok_bad:
            return False, 'negative for %s not caught' % iid
    return True, 'compliant all-green(%d/%d) + %d negatives red' % (len(INTENTS), len(INTENTS), len(negatives))


if __name__ == '__main__':
    ok, detail = self_test()
    print('architecture-oracle self_test %s %s' % ('PASS' if ok else 'FAIL', detail))
    raise SystemExit(0 if ok else 1)
