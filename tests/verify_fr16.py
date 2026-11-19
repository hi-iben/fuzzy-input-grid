#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_fr16.py — FR-16 异步审批承重墙验收（MVP 方案 §六 五条＋六块）。

Node 驱动 governance/approval-store.js 真实模块；每条验收对应一个可证伪断言。
MUST NOT 用 mock 替身冒充实现——直接 require 真实模块。
"""
import json
import os
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PROBE = r'''
(function () {
  const out = {};
  const A = require('./governance/approval-store.js');
  const S = A.STATUS;
  function mark(id, ok, err) {
    out[id] = Boolean(ok);
    if (!ok && err !== undefined) out[id + '_err'] = String(err);
  }
  function attempt(id, fn) {
    try { mark(id, fn()); } catch (e) { mark(id, false, (e && e.message) || e); }
  }
  function fresh(extra) {
    return new A.ApprovalStore(Object.assign({ now: function () { return 1000; } }, extra || {}));
  }
  const tool = { tool: 'cloud_upload', params: { file: 'a.zip' },
                 reversible: false, impact: '不可逆上传', rollback: '无',
                 snapshot: { code: 'v1' }, expires_at: 9000 };

  // F1 六块1/2：状态机 awaiting；可逆动作 auto 不写 Proposal
  attempt('F1', function () {
    const st = fresh();
    const run = st.createRun({ objective: 'x', irreversible_actions: ['cloud_upload'],
                               accountable_person_id: 'ben' });
    const p = st.propose(run.id, tool);
    const auto = st.propose(run.id, { tool: 'read', params: {}, reversible: true });
    return p.kind === 'proposal' && p.status === S.AWAITING && auto.kind === 'auto';
  });

  // F2 验收2：无 ApprovalRecord 不得迁移 executed
  attempt('F2', function () {
    const st = fresh();
    const run = st.createRun({ irreversible_actions: ['cloud_upload'], accountable_person_id: 'b' });
    const p = st.propose(run.id, tool);
    const c = st.commit(p.id);
    return c.ok === false && c.reason === 'no_valid_approval' &&
           st.getProposal(p.id).status === S.AWAITING;
  });

  // F3 验收3：审批 hash 不符 → invalidated，commit 不得执行
  attempt('F3', function () {
    const st = fresh();
    const run = st.createRun({ irreversible_actions: ['x'], accountable_person_id: 'b' });
    const p = st.propose(run.id, tool);
    const d = st.decide(p.id, { approver_id: 'b', proposal_hash: 'wrong', approve: true });
    const c = st.commit(p.id);
    return d.ok === false && d.reason === 'hash_mismatch' &&
           st.getProposal(p.id).status === S.INVALIDATED && c.ok === false;
  });

  // F4 验收4：Revalidate 失败 → invalidated，不硬执行
  attempt('F4', function () {
    const st = fresh({ revalidator: function () { return false; } });
    const run = st.createRun({ irreversible_actions: ['x'], accountable_person_id: 'b' });
    const p = st.propose(run.id, tool);
    st.decide(p.id, { approver_id: 'b', proposal_hash: p.proposal_hash, approve: true });
    const c = st.commit(p.id);
    return c.ok === false && c.reason === 'revalidate_failed' &&
           st.getProposal(p.id).status === S.INVALIDATED;
  });

  // F5 验收5：超时 fail-closed，human_required 绝不自动放行
  attempt('F5', function () {
    let t = 1000;
    const st = fresh({ now: function () { return t; } });
    const run = st.createRun({ irreversible_actions: ['x'], accountable_person_id: 'b' });
    const p = st.propose(run.id, tool);          // expires_at=9000
    t = 10000;                                   // 超时
    const c = st.commit(p.id);
    return c.ok === false && c.reason === 'expired' &&
           st.getProposal(p.id).status === S.EXPIRED;
  });

  // F6 验收1＋六块3：链路内无同步等待；hash 一致审批 → executed；幂等 no-op
  attempt('F6', function () {
    let calls = 0;
    const st = fresh({ executor: function () { calls++; return { ok: true }; } });
    const run = st.createRun({ irreversible_actions: ['x'], accountable_person_id: 'b' });
    const p = st.propose(run.id, tool);
    st.decide(p.id, { approver_id: 'b', proposal_hash: p.proposal_hash, approve: true });
    const c1 = st.commit(p.id);
    const c2 = st.commit(p.id);
    return c1.ok === true && c1.status === S.EXECUTED &&
           c2.ok === true && calls === 1 &&   // 幂等：副作用只一次
           st.getApproval(p.id).proposal_hash === p.proposal_hash;
  });

  // F7 六块4：快照不可变（propose 后改入参不影响已存快照）
  attempt('F7', function () {
    const st = fresh();
    const run = st.createRun({ irreversible_actions: ['x'], accountable_person_id: 'b' });
    const input = { tool: 'upload', params: { a: 1 }, reversible: false,
                    snapshot: { code: 'v1' } };
    const p = st.propose(run.id, input);
    input.snapshot.code = 'v2';
    return st.getProposal(p.id).snapshot.code === 'v1';
  });

  process.stdout.write(JSON.stringify(out));
})();
'''

NAMES = {
    "F1": "六块1/2：持久化状态机 awaiting ＋ 可逆动作 auto 不写 Proposal",
    "F2": "验收2：无 ApprovalRecord 不得迁移 executed",
    "F3": "验收3：审批 hash 不符即 invalidated，不执行",
    "F4": "验收4：Revalidate 失败即 invalidated，不硬执行",
    "F5": "验收5：超时 fail-closed，绝不自动放行",
    "F6": "验收1＋六块3：hash 一致→executed，幂等副作用仅一次",
    "F7": "六块4：不可变快照，改入参不影响已存快照",
}


def main():
    cp = subprocess.run(["node", "-e", PROBE], cwd=ROOT,
                        capture_output=True, text=True, encoding="utf-8",
                        errors="replace")
    if cp.returncode != 0:
        print("[ENV] node rc=%d stderr=%s" % (cp.returncode, cp.stderr[-1200:]))
        return 2
    try:
        results = json.loads(cp.stdout.strip())
    except Exception as exc:
        print("[ENV] bad json: %s | %s" % (exc, cp.stdout[-1200:]))
        return 2
    fails = []
    for rid, name in NAMES.items():
        ok = results.get(rid) is True
        if not ok:
            fails.append(rid)
        print("%-4s %-4s %s%s" % (rid, "PASS" if ok else "FAIL", name,
              " | " + str(results.get(rid + "_err") or results.get(rid)) if not ok else ""))
    print("-" * 64)
    print("RESULT: FR16-FAIL=%d RC=%d" % (len(fails), 0 if not fails else 1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
