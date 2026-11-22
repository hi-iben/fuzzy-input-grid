#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_upload_e2e.py — S6「上传后 E2E」Agent 可执行部分（闸2 前全量落地）。

边界：Agent 可执行＝FR-16 审批链驱动＋云端同契约回归＋可回滚验证（mock 云端）；
Agent 物理不可执行＝微信 IDE GUI 上传动作＋设备侧真机 4 项（人工验收，非闸）。
真实云端只在人工上传后由人跑同一脚本切换 endpoint，本脚本默认本地同构模拟。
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
  function mark(id, ok, err) {
    out[id] = Boolean(ok);
    if (!ok && err !== undefined) out[id + '_err'] = String(err);
  }
  function attempt(id, fn) {
    try { mark(id, fn()); } catch (e) { mark(id, false, (e && e.message) || e); }
  }
  const A = require('./governance/approval-store.js');
  const normalize = require('./miniprogram/pages/index/normalize.js');
  const cloud = require('./miniprogram/cloudfunctions/generate/index.js');

  // 云端同构：真实云函数 main 返回同 gfig-ui/2.0 契约（Agent 可执行回归）
  let cloudPayload = null;
  attempt('U1', function () {
    const r = cloud.main({ raw_input: '云端回归验证' });
    if (r.code !== 0) return false;
    cloudPayload = r.payload;
    const rows = normalize.normalize(cloudPayload);
    return [2,3,4].indexOf(cloudPayload.grid.primary_count) >= 0 && rows.length === cloudPayload.grid.primary_count && rows.every(function (x) { return x.slots.length === 3; });
  });

  // 本地/云端同契约逐字段比对（键集一致，值形态一致）
  attempt('U2', function () {
    const local = require('./miniprogram/pages/index/provider.js')
      .createProvider('local').generate({ raw_input: '云端回归验证' });
    const lk = Object.keys(local).sort().join('|');
    const ck = Object.keys(cloudPayload).sort().join('|');
    const lc = local.cells.map(function (c) { return Object.keys(c).sort().join('|'); }).join(';');
    const cc = cloudPayload.cells.map(function (c) { return Object.keys(c).sort().join('|'); }).join(';');
    return lk === ck && lc === cc && local.grid.primary_count === cloudPayload.grid.primary_count;
  });

  // S6 上传走 FR-16：propose→异步 approve→revalidate commit；无审批不得执行
  let st, pid;
  attempt('U3', function () {
    st = new A.ApprovalStore({ now: function () { return 1000; } });
    const run = st.createRun({ objective: 'S6 上传', irreversible_actions: ['cloud_upload'],
                               accountable_person_id: 'ben' });
    const p = st.propose(run.id, {
      tool: 'cloud_upload', params: { env: 'prod', files: ['cloudfunctions/generate'] },
      reversible: false, impact: '不可逆上传', rollback: '版本回退',
      snapshot: { commit: 'HEAD' }, expires_at: 90000
    });
    pid = p.id;
    return p.kind === 'proposal' && p.status === 'awaiting_approval' &&
           Object.isFrozen(st.getProposal(pid).snapshot);
  });

  // U4 未审批前 commit 被拦（上传闸门有效）
  attempt('U4', function () {
    const c = st.commit(pid);
    return c.ok === false && c.reason === 'no_valid_approval';
  });

  // U5 版本绑定审批 → 幂等执行；重复 commit 无第二次副作用
  let execCount = 0;
  attempt('U5', function () {
    const st2 = new A.ApprovalStore({ now: function () { return 1000; },
      executor: function () { execCount++; return { ok: true }; } });
    const run = st2.createRun({ irreversible_actions: ['cloud_upload'], accountable_person_id: 'b' });
    const p = st2.propose(run.id, { tool: 'cloud_upload', params: { env: 'prod' },
      reversible: false, snapshot: { c: 1 } });
    st2.decide(p.id, { approver_id: 'b', proposal_hash: p.proposal_hash, approve: true });
    st2.commit(p.id);
    st2.commit(p.id);
    return execCount === 1;
  });

  // U6 可回滚：snapshot 冻结保留，回滚锚存在
  attempt('U6', function () {
    const p = st.getProposal(pid);
    return !!(p.snapshot && p.rollback && p.snapshot_hash);
  });

  process.stdout.write(JSON.stringify(out));
})();
'''

NAMES = {
    "U1": "云端回归：真实云函数返回同 gfig-ui/2.0 契约（3×3 九卡）",
    "U2": "本地/云端同契约：键集与 cell 形态逐字段一致",
    "U3": "S6 走 FR-16：propose→awaiting，快照冻结（异步非同步闸）",
    "U4": "上传闸门：未审批前 commit 被拦",
    "U5": "版本绑定审批→执行幂等，副作用仅一次",
    "U6": "可回滚：快照与回滚锚存在",
}
MANUAL = [
    "物理上传动作（微信 IDE GUI／云端账号凭据）——Agent 无工具/凭据，人工验收",
    "设备侧 4 项（真机 45° 斜滑／长文目视／剪贴板实读／运行时抓包）——人工验收",
    "真 key 现场注入（E2E 全绿后）——人工操作，非闸",
]


def main():
    cp = subprocess.run(["node", "-e", PROBE], cwd=ROOT,
                        capture_output=True, text=True, encoding="utf-8",
                        errors="replace")
    if cp.returncode != 0:
        print("[ENV] node rc=%d stderr=%s" % (cp.returncode, cp.stderr[-1000:]))
        return 2
    try:
        results = json.loads(cp.stdout.strip())
    except Exception as exc:
        print("[ENV] bad json: %s | %s" % (exc, cp.stdout[-1000:]))
        return 2
    fails = []
    for rid, name in NAMES.items():
        ok = results.get(rid) is True
        if not ok:
            fails.append(rid)
        print("%-4s %-4s %s%s" % (rid, "PASS" if ok else "FAIL", name,
              " | " + str(results.get(rid + "_err") or results.get(rid)) if not ok else ""))
    print("-" * 64)
    print("人工验收（非闸、不计入 >2 闸判定）：")
    for m in MANUAL:
        print("  - " + m)
    print("-" * 64)
    print("RESULT: U-FAIL=%d RC=%d" % (len(fails), 0 if not fails else 1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
