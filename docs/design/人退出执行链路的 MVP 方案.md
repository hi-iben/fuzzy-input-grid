---
title: 人退出执行链路的 MVP 方案
id: fig-human-out-of-loop-mvp
type: spec
asset_class: doc
domain: process-governance
status: active
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-12
tags: [人退出执行链路, MVP, 承重墙, 持久化审批, 不可逆点闸门, fail-closed]
---

# 人退出执行链路的 MVP 方案

> **v1.1.0 单一源订正（2026-11-19）**：本件是**六块承重墙的实现正文**，机制表述（学术定位／三面契约／交接契约／验收底线）的唯一真源＝`docs/design/human-out-of-loop-tripartite-contract.md`。本件只管「怎么实现六块」，不重述机制定义；两处冲突以总纲为准。FR-01～17 条款锚仍见 `human-out-of-loop-framework.md`。

> **结论前置（定位与指针）**：本件＝「人退出执行链路」的**系统实现层承重墙**（持久化审批状态机、不可逆点闸门、版本绑定审批、不可变快照与 Revalidate、超时 fail-closed、不持等待的决策终端），与治理层的 `docs/design/human-out-of-loop-framework.md`（阶段契约、人机边界判据、正向设计优先、事件驱动）**互补不重叠**：框架给判据与阶段，本件给承重墙与验收六条。**适用判据**：项目一旦存在不可逆动作即 MUST 采用本件六块；无不可逆动作者可后置（形态②个人内测不接云端、不提审、不上传，当前无不可逆动作，判定见 `docs/design/form2-ui-implementation-plan.md` §2.2），触发条件见 §九。**验收 ID 映射**：§八 六条依次对应 `SR-01`～`SR-06`（用于可追溯与机检引用；与框架 `FR-xx`、形态② `REQ-xx` 属不同命名空间）。正文为 ben 原文，Agent MUST NOT 改写其语义。

## 零、一句话定义

**只做六块承重墙：持久化审批状态机、不可逆点闸门、审批绑定 `proposal_hash`、不可变快照 + 恢复前 Revalidate、超时 fail-closed、终端只做决策不持等待。其余全部后置。**

判断标准：**砍掉之后，系统是否退化为“弹窗式审批”或“人肉卡点”。会退化的必须留；不会的，MVP 不做。**

---

## 一、MVP 边界

| 做 | 不做（后置） |
|---|---|
| 一个 Run 入口冻结：目标、硬约束、不可逆动作清单、具名担责人 | 三档 auto/single/dual → 先二分：`auto` / `human_required` |
| 一个持久化状态机 | 双人复核、多级授权 |
| 一个不可逆点闸门 | 三管道可观测性、完整指标表 |
| 审批绑定 `proposal_hash` + 幂等键 | 反馈回流自动化、渐进放权 |
| 不可变快照 + 恢复前 Revalidate | 三面分离与三份交接契约 |
| 超时 fail-closed | 角色注册表 → 先一个 `accountable_person_id` |
| 终端只展示快照 + 提交决策，服务端持状态 | FailureMatrix 完整版 → 先“失败即 fail-loud，不找人” |
| 一个审计日志表 | 机检自身被机检、RTC、理解力缺口度量 |

---

## 二、MVP 架构

```
入口冻结（人一次）
  │ Run: objective / hard_constraints / irreversible_actions[] / accountable_person_id
  ▼
执行器（持久化状态机）
  │ 可逆步骤：直接跑
  │ 不可逆步骤：写 Proposal → awaiting_approval → 释放 worker
  ▼
审批表（持久化）
  │ proposal_hash / idempotency_key / snapshot / approver / decision / expires_at
  ▼
决策终端（小程序 / Slack / CLI 均可）
  │ 只展示快照 + 提交决策；不保持连接、不持等待
  ▼
恢复执行
  │ Revalidate → 校验 ApprovalRecord 与 proposal_hash 一致
  │ → 幂等 commit → Verify → executed
```

MVP 不切三面，只切四段：**入口一次、执行连续、审批持久、终端不持等待。**

---

## 三、状态机（唯一权威状态源）

```
running
  │ 遇不可逆动作
  ▼
awaiting_approval
  ├── approve → approved → executed
  ├── reject  → rejected（终态）
  ├── timeout → expired（高风险默认拒绝，不自动放行）
  └── 参数变更 → invalidated → 重新 PROPOSE
```

**硬规则（落在数据库约束或状态机迁移函数，不是 `if approved`）** ：

1. 迁移到 `executed` 前，必须存在 `ApprovalRecord` 且 `approval.proposal_hash == proposal.proposal_hash`。
2. `idempotency_key` 唯一索引；重复 commit 是 no-op。
3. `snapshot` 不可变；Proposal 一旦写入，快照哈希不可改。
4. 恢复执行前必须 Revalidate；前置条件不成立 → `invalidated`，不硬执行。
5. 超时只走 `expired`；`human_required` 动作绝不超时自动放行。

---

## 四、三个对象 + 硬约束

### 1. `Run`

| 字段 | 说明 |
|---|---|
| `run_id` | 稳定业务标识，如 `{tenant}:{biz}:{action}`，不用随机 UUID |
| `objective` | 要达成什么 |
| `hard_constraints` | 不可触碰红线 |
| `irreversible_actions[]` | 哪些工具/动作必须走闸门 |
| `accountable_person_id` | 具名担责人，入口必填 |
| `status` | running / completed / failed |

### 2. `Proposal`

| 字段 | 说明 |
|---|---|
| `proposal_id` | 唯一 |
| `run_id` | 所属 Run |
| `tool` / `params` | 精确工具与参数，不是摘要 |
| `proposal_hash` | 对 tool+params+snapshot_hash 的哈希 |
| `idempotency_key` | 唯一索引，绑定一次副作用 |
| `snapshot_ref` / `snapshot_hash` | 当时数据的不可变副本 |
| `impact` / `rollback` | 最坏影响与回滚方案 |
| `status` | awaiting_approval / approved / executed / rejected / expired / invalidated |
| `expires_at` | 超时时间；到期 fail-closed |

### 3. `ApprovalRecord`

| 字段 | 说明 |
|---|---|
| `proposal_id` | 绑定具体提议 |
| `proposal_hash` | 审批时所见版本的哈希 |
| `approver_id` | 具名审批人 |
| `decision` | approve / reject |
| `timestamp` | 审批时间 |

**审批只覆盖一个精确版本**：参数变、快照变，`proposal_hash` 变，原审批自动失效。

---

## 五、四个接口

| 接口 | 作用 | 关键约束 |
|---|---|---|
| `POST /runs` | 入口冻结，创建 Run | `irreversible_actions` 与 `accountable_person_id` 必填；冻结后不可变 |
| `POST /proposals` | 执行器遇不可逆动作，写 Proposal | 落不可变快照；状态 `awaiting_approval`；释放 worker |
| `POST /approvals` | 终端提交决策 | 服务端校验 `proposal_hash` 与当前 Proposal 一致才写 ApprovalRecord |
| `GET /runs/{id}` | 查询状态 | 终端轮询用；不依赖 SSE，不要求前端保持连接 |

**恢复逻辑**：执行器定时或事件驱动扫描 `awaiting_approval` 且已有有效 `ApprovalRecord` 的 Proposal → Revalidate 快照前置条件 → 幂等 commit → Verify → `executed`。超时无审批 → `expired`。

---

## 六、终端最小信息集

每条审批请求必须自包含：

- 工具名、目标对象、精确参数；
- 数据血缘（这个提议由哪些输入产生）；
- 触及权限与最坏影响；
- 回滚方案；
- 不可变快照或 Diff/Dry Run；
- `expires_at` 与超时默认动作（拒绝）；
- 证据链接。

**终端只做三件事**：展示快照、接收决策、提交决策。提交即关闭；用户离开页面、断连、换设备都不影响服务端状态与恢复。

---

## 七、施工步骤（4 周）

| 周 | 动作 | 验收 |
|---|---|---|
| **第1周** | 建三张表：Run / Proposal / ApprovalRecord；实现状态机与硬规则 | 无有效 ApprovalRecord 不得 `executed`；重复 commit 不重复执行 |
| **第2周** | 把现有同步审批改异步：写 Proposal + 释放 worker + 轮询恢复 | 人离线数小时不阻塞；重启后能恢复 |
| **第3周** | 加不可变快照、恢复前 Revalidate、超时 fail-closed、幂等键唯一索引 | 三小时后订单取消不会硬退；超时不自动放行；同一副作用只执行一次 |
| **第4周** | 终端只做决策入口；跑一条真实不可逆动作端到端 | 前端断开不影响审批与恢复；批的就是执行的那个动作 |

**不要在第1周就做度量、反馈、双人复核、三档分级、三管道。**

---

## 八、MVP 验收清单（6条，可勾选）

- [ ] 执行链路内没有同步等待人的节点；审批是持久化状态，人不在不阻塞其他任务。
- [ ] 没有 `ApprovalRecord` 且 `proposal_hash` 一致的记录，状态不得迁移到 `executed`。
- [ ] 恢复执行前必须 Revalidate 快照；前置条件不成立走 `invalidated`，不硬执行。
- [ ] 同一 `idempotency_key` 只产生一次副作用；重复 commit 是 no-op。
- [ ] 超时只能 `expired` fail-closed；`human_required` 动作绝不超时自动放行。
- [ ] 终端只展示快照 + 提交决策，不持等待；前端断连不影响审批与恢复。

六条全过，MVP 成立。任何一条不过，系统就退化为“弹窗式审批”或“人肉卡点”。

---

## 九、MVP 之后再加什么（触发条件）

| 加什么 | 触发条件 |
|---|---|
| auto/single/dual 三档分级 | 审批门过多，人开始疲劳 |
| 工具接入 `required` 声明、三权分离 | 出现权限绕过风险 |
| 三管道可观测性、审批密度/一次通过率/异常逃逸率 | 需要回答“人是否真的退出了循环” |
| 入口 FailureMatrix 完整版 | 链内仍出现“等人补料/等人裁决” |
| 反馈回流、渐进放权 | 审批密度下降但门禁未同步收缩 |
| 三面分离与交接契约 | 多团队协作、规模超出单执行器 |

**演进原则**：每一阶段由前一阶段的证据授权，不由“架构更完整”的意愿驱动。

---

## 十、一句话收束

**MVP 不是完整方案的缩水版，而是完整方案的承重墙**：一个持久化状态机、一个不可逆点闸门、一条版本绑定审批、一份不可变快照 + Revalidate、一个超时 fail-closed、一个不持等待的终端。这六块在，系统就“停得住、恢复得了、不重复执行、批的就是执行的那个动作”；这六块不在，后面加多少度量、反馈、三面分离，都是在弹窗上刷漆。