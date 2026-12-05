#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""spec_gate.py — 规格驱动契约治理骨架的 CI 编排器（six-step）。

六步链路：spec-test → property-test → mutation-sample → status-gen → diff-report → gate-self-test。
接入既有 tests/precommit_gate.py（不另起平行工作流）。

设计纪律：
- status.json 由本脚本生成，人 MUST NOT 手改；报告只读它，只输出 diff。
- **幂等**：规格状态与断言明细均无变化时 MUST NOT 写盘（含时间戳）。否则「跑闸」本身会制造脏文件，与派生/源分离闸互相拉扯。因此 `generated_at`／`head_commit` 表示「最后一次状态快照的时刻与提交」，不随每次跑闸刷新。
- specs.yaml 首版零 defect_id；每条 active 规格 MUST 有可执行断言＋变异用例。
- 同类缺陷第二次：由 defects.yaml 计数，>=2 输出「机制缺失工单」提示（流程 C）。
- 报告约束（流程 E）：无新增时明确输出「状态不变，无动作」，禁止全量复盘。

用法：
  python tests/spec/spec_gate.py              # 全链路（CI）
  python tests/spec/spec_gate.py --diff       # 只看状态 diff
"""
import argparse
import datetime
import importlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SPECS = os.path.join(ROOT, 'governance', 'specs.yaml')
DEFECTS = os.path.join(ROOT, 'governance', 'defects.yaml')
STATUS = os.path.join(ROOT, 'governance', 'status.json')
sys.path.insert(0, HERE)

from yaml_lite import parse_list  # noqa: E402


def head_commit():
    r = subprocess.run(['git', 'log', '-1', '--format=%h'], cwd=ROOT,
                       capture_output=True, text=True, encoding='utf-8')
    return r.stdout.strip() if r.returncode == 0 else 'unknown'


def load_specs():
    specs = parse_list(SPECS)
    required = ('id', 'source', 'scope', 'assertion', 'mutation_case')
    for s in specs:
        missing = [k for k in required if not s.get(k)]
        if missing:
            raise ValueError('spec %s missing required fields: %s' % (s.get('id'), missing))
    return specs


def run_assertion(assertion):
    """assertion 形如 tests/spec/test_x.py::test_fn。"""
    mod_path, fn_name = assertion.split('::')
    mod_name = os.path.splitext(os.path.basename(mod_path))[0]
    m = importlib.import_module(mod_name)
    fn = getattr(m, fn_name)
    return fn()  # (bool, detail)


def run_mutation(spec):
    """从 mutation_case 路径导入模块，调 verify() -> (red:bool, detail)。"""
    path = spec['mutation_case']
    mod_name = os.path.splitext(os.path.basename(path))[0]
    full = os.path.splitext(path.replace('/', '.'))[0]
    # 兼容 tests/spec/mutations/x.py 与 mutations/x.py 两种写法
    candidates = [full, 'mutations.' + mod_name]
    for name in candidates:
        try:
            m = importlib.import_module(name)
            break
        except ImportError:
            continue
    else:
        return False, 'mutation module not importable: %s' % path
    if not hasattr(m, 'verify'):
        return False, 'mutation module has no verify(): %s' % path
    return m.verify()


def step_spec_test(specs):
    out = {}
    for s in specs:
        sid = s['id']
        try:
            ok, detail = run_assertion(s['assertion'])
        except Exception as e:  # noqa: BLE001
            ok, detail = False, '%s: %s' % (type(e).__name__, e)
        out[sid] = {'ok': bool(ok), 'detail': str(detail)}
    return out


def step_mutation(specs):
    out = {}
    for s in specs:
        if s.get('status') != 'active':
            continue
        sid = s['id']
        try:
            red, detail = run_mutation(s)
            out[sid] = {'red': bool(red), 'detail': str(detail)}
        except Exception as e:  # noqa: BLE001 — fail-loud：变异脚本异常单独标记，不混同「未变红」
            out[sid] = {'red': False, 'error': True,
                        'detail': '%s: %s' % (type(e).__name__, e)}
    return out


def step_gate_self_test(spec_results, mut_results):
    """合规 fixture 必绿（assertion PASS）＋违规 fixture 必红（mutation red）。"""
    fails = []
    for sid, r in spec_results.items():
        if not r['ok']:
            fails.append('%s assertion not green' % sid)
    for sid, r in mut_results.items():
        if r.get('error'):
            fails.append('%s mutation script ERROR: %s' % (sid, r['detail']))
        elif not r['red']:
            fails.append('%s mutation not red' % sid)
    return (len(fails) == 0), fails


def load_prev_status():
    """基线：优先本地已生成的 status.json（工作流连续运行），其次 git HEAD。"""
    if os.path.isfile(STATUS):
        try:
            with open(STATUS, encoding='utf-8') as f:
                return json.load(f)
        except (OSError, ValueError):
            pass
    r = subprocess.run(['git', 'show', 'HEAD:governance/status.json'], cwd=ROOT,
                       capture_output=True, text=True, encoding='utf-8')
    if r.returncode == 0:
        try:
            return json.loads(r.stdout)
        except ValueError:
            pass
    return {'specs': {}}


def step_status_gen(specs, spec_results, mut_results, commit):
    """生成 status.json（唯一由 CI 写）；幂等：状态与明细无变化则不落盘。

    last_pass_commit 只在「本次 pass 且上次非 pass」时前移到当前 commit，
    状态不变时保留旧值 —— 否则每次跑闸都因 commit 变化而重写文件。
    """
    prev_doc = load_prev_status()
    prev = prev_doc.get('specs', {})
    rows = {}
    for s in specs:
        sid = s['id']
        ar = spec_results.get(sid, {})
        mr = mut_results.get(sid, {})
        status = 'pass' if ar.get('ok') and mr.get('red', True) else 'fail'
        old = prev.get(sid, {})
        delta = None
        if not old:
            delta = 'new'
        elif old.get('status') != status:
            delta = status
        if status == 'pass':
            last_pass = commit if old.get('status') != 'pass' else (
                old.get('last_pass_commit') or commit)
        else:
            last_pass = old.get('last_pass_commit')
        rows[sid] = {
            'assertion': s['assertion'],
            'last_pass_commit': last_pass,
            'status': status,
            'delta': delta,
            'mutation_verified': bool(mr.get('red')),
            'detail': ar.get('detail', '')
        }
    if prev == rows:
        return prev_doc
    doc = {
        'generated_at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
        'generated_by': 'CI:tests/spec/spec_gate.py',
        'head_commit': commit,
        'specs': rows,
    }
    os.makedirs(os.path.dirname(STATUS), exist_ok=True)
    with open(STATUS, 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
        f.write('\n')
    return doc


def step_diff_report(doc):
    """流程 E：只读 status.json，只输出变化行；无新增输出「状态不变，无动作」。"""
    changes = []
    for sid, row in doc['specs'].items():
        if row.get('delta'):
            changes.append('- %s: %s (%s)' % (sid, row['delta'], row['status']))
    if not changes:
        print('状态不变，无动作')
    else:
        print('本轮变化：')
        for c in changes:
            print('  ' + c)
    return changes


def step_defect_audit():
    """流程 C：同类缺陷计数 >=2 -> 机制缺失工单提示。"""
    if not os.path.isfile(DEFECTS):
        return []
    defects = parse_list(DEFECTS)
    by_spec = {}
    for d in defects:
        sid = d.get('spec_id')
        if sid:
            by_spec.setdefault(sid, []).append(d.get('defect_id'))
    tickets = []
    for sid, ids in by_spec.items():
        if len(ids) >= 2:
            tickets.append('MECHANISM-GAP: %s 同类缺陷 %d 次（%s），须查规格缺失/断言弱/门禁未接，不直接修'
                           % (sid, len(ids), ','.join(str(x) for x in ids)))
    return tickets


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--diff', action='store_true', help='只看状态 diff（读 status.json）')
    args = ap.parse_args()

    if args.diff:
        if not os.path.isfile(STATUS):
            print('无 status.json，无动作')
            return 0
        with open(STATUS, encoding='utf-8') as f:
            step_diff_report(json.load(f))
        return 0

    specs = load_specs()
    commit = head_commit()

    # 1 spec-test + 2 property-test（本骨架 property 即 assertion 的不变量式判定）
    spec_results = step_spec_test(specs)
    # 3 mutation-sample
    mut_results = step_mutation(specs)
    # 4 status-gen
    doc = step_status_gen(specs, spec_results, mut_results, commit)
    # 5 diff-report
    step_diff_report(doc)
    # 6 gate-self-test
    ok, fails = step_gate_self_test(spec_results, mut_results)

    # 流程 C：同类缺陷工单
    for t in step_defect_audit():
        print('[WARN] ' + t)

    if not ok:
        for f in fails:
            sys.stderr.write('[SPEC-GATE FAIL] %s\n' % f)
        return 1
    print('[OK] spec-gate 全绿：%d 规格断言合规＋变异必红' % len(specs))
    return 0


if __name__ == '__main__':
    sys.exit(main())
