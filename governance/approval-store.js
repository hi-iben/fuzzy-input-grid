/**
 * approval-store.js — FR-16 异步审批承重墙实现（六块，MVP 方案 §三/§四）
 *
 * 六块：①持久化状态机 ②只闸不可逆点 ③审批绑定 proposal_hash＋幂等键
 * ④不可变快照＋Revalidate ⑤超时 fail-closed ⑥终端不持等待（异步决策）
 * 硬规则落在迁移函数（非 if approved）；内存持久化，接口可换 DB 实现。
 *
 * 机制真源＝docs/design/人退出执行链路的 MVP 方案.md；本文件只实现，不重述定义。
 */
'use strict';

const crypto = require('crypto');

const STATUS = Object.freeze({
  RUNNING: 'running', AWAITING: 'awaiting_approval', APPROVED: 'approved',
  EXECUTED: 'executed', REJECTED: 'rejected', EXPIRED: 'expired',
  INVALIDATED: 'invalidated'
});

function hash(x) {
  return crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
}

class ApprovalStore {
  constructor(opts) {
    const o = opts || {};
    this.now = o.now || function () { return Date.now(); };
    this.runs = new Map();
    this.proposals = new Map();
    this.approvals = new Map();
    this.idempotency = new Set();
    this.executor = o.executor || function () { return { ok: true }; };
    this.revalidator = o.revalidator || function () { return true; };
  }

  /** ① 入口冻结：创建 Run；冻结后不可变。 */
  createRun(run) {
    if (!run || !Array.isArray(run.irreversible_actions) ||
        !run.accountable_person_id) {
      throw new Error('RUN_INVALID: irreversible_actions 与 accountable_person_id 必填');
    }
    const id = run.id || hash({ run: run.objective, t: this.now() });
    const rec = Object.freeze({
      id: id, objective: run.objective,
      irreversible_actions: Object.freeze(run.irreversible_actions.slice()),
      accountable_person_id: run.accountable_person_id,
      status: STATUS.RUNNING
    });
    this.runs.set(id, rec);
    return rec;
  }

  /** ②④ 遇不可逆动作：写 Proposal＋不可变快照，状态 awaiting，释放 worker（同步返回）。 */
  propose(runId, spec) {
    const run = this.runs.get(runId);
    if (!run) throw new Error('RUN_NOT_FOUND');
    // ② 只闸不可逆点：可逆动作直放，不写 Proposal
    if (spec.reversible === true) {
      return { kind: 'auto', runId: runId, result: this.executor(spec) };
    }
    if (!spec.tool || spec.params === undefined) {
      throw new Error('PROPOSAL_INVALID: tool 与 params 必填');
    }
    const snapshot = Object.freeze(JSON.parse(JSON.stringify(
      spec.snapshot !== undefined ? spec.snapshot : {})));
    const snapshotHash = hash(snapshot);
    const proposalHash = hash({ tool: spec.tool, params: spec.params,
                                snapshot_hash: snapshotHash });
    const key = spec.idempotency_key || hash({ proposal_hash: proposalHash, run: runId });
    if (this.idempotency.has(key)) {
      return { kind: 'noop', reason: 'idempotent', idempotency_key: key };
    }
    const p = Object.freeze({
      id: hash({ proposal_hash: proposalHash, t: this.now(), n: this.proposals.size }),
      runId: runId, tool: spec.tool,
      params: Object.freeze(JSON.parse(JSON.stringify(spec.params))),
      proposal_hash: proposalHash, idempotency_key: key,
      snapshot: snapshot, snapshot_hash: snapshotHash,
      impact: spec.impact, rollback: spec.rollback,
      expires_at: spec.expires_at || (this.now() + (spec.ttl_ms || 86400000)),
      status: STATUS.AWAITING
    });
    this.proposals.set(p.id, p);
    // worker 已释放：approve 由外部异步调用，本函数不同步等待
    return { kind: 'proposal', id: p.id, status: p.status,
             proposal_hash: proposalHash, expires_at: p.expires_at };
  }

  /** ⑥ 终端提交决策：服务端校验 hash 一致；人不同步持等待。 */
  decide(proposalId, decision) {
    const p = this.proposals.get(proposalId);
    if (!p) throw new Error('PROPOSAL_NOT_FOUND');
    if (p.status !== STATUS.AWAITING) {
      return { ok: false, reason: 'not_awaiting', status: p.status };
    }
    if (this.now() > p.expires_at) {
      this._setStatus(p, STATUS.EXPIRED);   // ⑤ 超时 fail-closed
      return { ok: false, reason: 'expired', status: STATUS.EXPIRED };
    }
    if (!decision || !decision.approver_id || !decision.proposal_hash) {
      throw new Error('DECISION_INVALID: approver_id 与 proposal_hash 必填');
    }
    if (decision.proposal_hash !== p.proposal_hash) {
      this._setStatus(p, STATUS.INVALIDATED);   // ③ 版本不符即失效
      return { ok: false, reason: 'hash_mismatch', status: STATUS.INVALIDATED };
    }
    const rec = Object.freeze({
      approver_id: decision.approver_id,
      proposal_hash: decision.proposal_hash,
      decision: decision.approve === true ? 'approve' : 'reject',
      timestamp: this.now()
    });
    this.approvals.set(proposalId, rec);
    this._setStatus(p, rec.decision === 'approve' ? STATUS.APPROVED : STATUS.REJECTED);
    return { ok: true, status: p.status };
  }

  /** ④⑤ 恢复执行：Revalidate → 校验 ApprovalRecord → 幂等提交；硬件规则在此。 */
  commit(proposalId) {
    const p = this.proposals.get(proposalId);
    if (!p) throw new Error('PROPOSAL_NOT_FOUND');
    if (this.now() > p.expires_at && p.status !== STATUS.EXECUTED) {
      this._setStatus(p, STATUS.EXPIRED);
      return { ok: false, reason: 'expired' };   // ⑤ 绝不超时自动放行
    }
    // ④ 恢复前 Revalidate：前置条件不成立 → invalidated，不硬执行
    if (this.revalidator(p) !== true) {
      this._setStatus(p, STATUS.INVALIDATED);
      return { ok: false, reason: 'revalidate_failed' };
    }
    // ③ 硬规则：无 ApprovalRecord 或 hash 不符，MUST NOT 迁移到 executed
    const ap = this.approvals.get(proposalId);
    if (!ap || ap.proposal_hash !== p.proposal_hash || ap.decision !== 'approve') {
      return { ok: false, reason: 'no_valid_approval' };
    }
    if (p.status === STATUS.EXECUTED) {
      return { ok: true, reason: 'already_executed', result: null };  // 幂等 no-op
    }
    if (this.idempotency.has(p.idempotency_key)) {
      return { ok: true, reason: 'idempotent_noop', result: null };
    }
    const result = this.executor({ tool: p.tool, params: p.params });
    this.idempotency.add(p.idempotency_key);
    this._setStatus(p, STATUS.EXECUTED);
    return { ok: true, status: STATUS.EXECUTED, result: result };
  }

  _setStatus(p, s) {
    // Proposal 内容不可变，仅状态可变（新建浅拷贝替换）
    this.proposals.set(p.id, Object.assign({}, p, { status: s }));
  }

  getProposal(id) { return this.proposals.get(id) || null; }
  getApproval(id) { return this.approvals.get(id) || null; }
}

module.exports = { ApprovalStore: ApprovalStore, STATUS: STATUS, hash: hash };
