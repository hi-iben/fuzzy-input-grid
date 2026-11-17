---
title: 现有实现与人机边界原则的差距复核（实现侧审计 + 落地规范方向）
id: fuzzy-input-grid-implementation-norm-gap
type: report
asset_class: doc
domain: asset-governance
status: active
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-16
tags: [审计, 人机边界, 介入计量, 不可逆动作, 落地规范, 资产盘点]
---

# 现有实现与人机边界原则的差距复核（2026-11-16）

> **结论前置**：目标原则（`HOTL` 基线＝阻塞性介入 ≤2、`HIC`＝指挥权与担责权留在人、执行链内趋近 `HOOTL`、不可逆动作走异步审批保留人类授权）在仓内**已有对应条款**（`FR-01`～`FR-17`），但**只有一条被真正实现成代码**——`tests/precommit_gate.py` 的提交前硬闸。其余三件（入口闸、不可逆动作审批、介入计量）**全部停留在文档**。
>
> 因此实现侧的差距不是"写错了"，而是**该有的执行器不存在**：规范要求"机器可裁的一律直取"，实现里却有三处把判定权推回人（`CONTRIBUTING.md:10` 的"FAIL 全部定性"、删除动作的"发令"、语义判据的字符串断言）；规范要求 fail-closed，实现里有两处 fail-open（`render.py` 放行 `schema_version=None`、非法 size 静默按 9 渲染）。
>
> **一句话**：现有实现是一条**跑得起来的流水线，但闸门只有一道，且闸门本身绑着一个即将作废的契约**。修正方向不是重写，是**把已有那道闸扩成闸表、并把缺的三件补成最小执行器**。

- 性质：实现侧审计 + 落地规范方向建议。审计对象是**仓内现有代码、脚本、规则文件、台账与夹具**，不是重构规划文本（规划另有专件：见 [规划覆盖复核](./refactor-planning-coverage-review-20261116.md)、[六基准执行复核](./refactor-six-baseline-review-20261116.md)）。
- 证据口径：`[W]` 本次实测（文件行号可核）；`[D]` 文档自述。
- 判定标尺：与 `FR-01`～`FR-17`、量化判据（阻塞性介入 ≤2）、承重墙六块、`SR-01`～`SR-06` 逐条比对；不采用外部术语做判据，外部命名只做映射。

## 1. 资产盘点（规则 / 记忆 / 案例 / 工具 / 设计稿）

用户问"现有与规范相关的资产在哪"。实测**在仓内，不在外部目录**，分布如下 `[W]`：

| 类 | 资产 | 位置 | 实际作用 |
|---|---|---|---|
| **规则** | `CONTRIBUTING.md`（2,954B） | 仓根 | 提交策略＝事件驱动自动提交；**人工闸四项正向清单**（push / 硬删含递归删除 / 跨仓移动 / 公开发布）；引用写法约束；门禁期望值 |
| | `tests/lint_docs.py` 规则 `L01`～`L08`（9,097B） | `tests/` | 文档治理八条机检：frontmatter 12 字段、双编号、K2 索引计数、计数口径、形态②限定句、悬空链接、台账齐备、过程资产不残留 |
| | `.gitignore` | 仓根 | 把闸账 `audit/` 排除在版本控制外（防自净成环） |
| **记忆** | `.workbuddy/memory/2026-11-09 / 11-10 / 11-11 / 11-13.md`（合计 76KB） | `.workbuddy/memory/` | 四份 append-only 工作日志；含「待发令（闸口）」节、逐次裁定记录、"四闸全绿"验证记录——**是本项目事实上的人工介入留痕** |
| **案例** | `tests/evidence-a1-a7.md` / `evidence-manifest.md` / `evidence-pointer-audit.md` | `tests/` | 验收证据与指针审计结论的可复算留痕 |
| | `_archive/20261110-pc-grid-v070/`（含 `verify_pc_grid.py` + golden 夹具） | `_archive/` | **退役先例的实物**：契约标 `superseded` + 归档 + 夹具留存，全套 10 文件 |
| | `_archive/20260630-engine-history/` | `_archive/` | 引擎层历史稿（2 文件） |
| | `.workbuddy/audit/_external-log-snapshot-20261113/`（含 1.8MB 运行日志 + `_manifest.md`） | `.workbuddy/audit/` | 外部故障快照与抓取脚本产物，含 manifest 说明 |
| **工具** | `tests/precommit_gate.py`（7,623B） | `tests/` | **本项目唯一已实现的硬闸**：三形态（`--mode full` / `--hook` / `--post`）、预跑强制、staged 陈旧检测、fail-loud（异常 → RC=2） |
| | `tests/hooks/pre-commit`（282B） | `tests/hooks/` | 薄壳钩子，只透传退出码，不含判定逻辑 |
| | `tests/verify_pc_ui.py`（24,174B）/ `tests/verify_form2_ui.py`（10,918B） | `tests/` | 两条轨道验收脚本；后者用 Node 直驱小程序真实 JS 模块 |
| | `.workbuddy/audit/_capture_external_logs.py`（11,506B） | `.workbuddy/audit/` | 外部日志抓取，产物带 manifest |
| **设计文档与草稿** | `docs/design/` 10 份（框架 / 实例化 / 执行复盘 / 承重墙 MVP / 入口闸契约 / 契约 / 方案 / 概念模型 / 抽象模型 / 资产指针台账 / 小程序 UI 规范 63,989B） | `docs/design/` | 规范主干：`FR-xx`、`SR-xx`、P/E/V、入口闸、承重墙 |
| | `docs/decisions/ADR-001`（许可姿态）、`ADR-002`（Skill 资产落点） | `docs/decisions/` | 决策留痕先例 |
| | `docs/compliance/` 5 份（AI 类目 / 备案 / 隐私 / 提审 / 提审文案清单） | `docs/compliance/` | 上架合规门（形态② 若进入提审即触发） |
| | `docs/research/` 5 份 + `external/` 4 份 | `docs/research/` | 评测与基准，含 C5 评测项 |
| | `docs/technical-debt.md`（14,861B）、`docs/P0-CLOSEOUT-EVIDENCE.md`（14,012B） | `docs/` | 债务登记（`TD-01`～`TD-03`）与 P0 收口证据 |
| | `engine/README.md`（3,281B） | `engine/` | **该目录仅此 1 个文件**，无任何代码或资产；却仍在 R7 待改述清单里 |

**盘点结论**：规则、记忆、案例、工具、设计稿五类齐全，**不缺资产，缺的是把资产接起来的执行器**。唯一真正"落地成代码"的规范是提交前硬闸 + 文档八条 lint。

## 2. 边界问题（人机边界被错置）

| ID | 现象（实测证据） | 被违反的原则 | 性质 |
|---|---|---|---|
| **B1** | `CONTRIBUTING.md:7` 的人工闸对"硬删（git 历史重写、**递归删除**）"只要求"停止并附明确理由呈报"——**没有 Proposal、没有快照、没有版本绑定、没有超时** `[W]` | `FR-16`：不可逆动作 MUST 走持久化审批承重墙；`SR-01`～`SR-06` 六条全无载体 | 人承担了本应由状态机承担的机械环节 |
| **B2** | `CONTRIBUTING.md:10` 规定 `verify_pc_ui.py` 期望"**轨道 R 的 FAIL 全部定性**、RC=0" `[W]` | `FR-02`（中间态由机检覆盖，不进人工）；`FR-17`（终验/裁决/审批不得混称） | "定性"＝人解释，判定权从机器移回人，且无格式、无留痕 |
| **B3** | `verify_pc_ui.py` 的 A5/A9 用字符串包含断言"必须出现五区块 / 3 列 × N 行 / 32 个占位符键" `[W]` | `FR-02`：语义结论 MUST NOT 由机检冒充 | 用"词在不在"代替"语义对不对"，机器被判成能裁语义 |
| **B4** | `contract.json` 的 `truth_source` 写死 FIG 绝对路径；`SKILL.md` 的规格指针指向 FIG `[D]` | 执行链内趋近 `HOOTL`（E 阶段不回头索取）；形态① 自包含 | 运行时依赖设计仓 ⇒ 执行末端必然断链 |
| **B5** | `miniprogram/pages/index/normalize.js` 强校验 `schema_version === 'gfig-ui/2.0'`；而 `docs/design/pc-ui-contract.md:173` 明文两契约 **MUST NOT 互相映射** `[W]` | 单一真源；"复用 Skill"这一形态② 规划前提 | 消费者越界做法定裁决；且"复用"在现行条款下**被明文禁止** |

**B5 的连带发现（范围级）**：形态②"复用 Skill"不是技术选择，而是**先要改契约条款**——现行文本把两套契约钉成互不相容。规划没有提这一步，等于把一条"违规动作"写成待办。

## 3. 范围问题（规范覆盖面被切小）

| ID | 现象（实测证据） | 后果 |
|---|---|---|
| **S1** | `precommit_gate.py:31-35` 的 `FULL_CHECKS` **写死三条命令**，其中第二条是老契约的 `verify_pc_ui.py` `[W]` | 新增交付物（Skill 资产、`references/`、`exports/`、小程序改动）**无闸位**；且 M7 一落地该闸永久阻塞 |
| **S2** | `verify_pc_ui.py:28` 的 `DEFAULT_SKILL` 硬编码单一安装路径 `[W]` | 验收范围＝单实例；换机/换账号即"找不到"，而现在把缺失判成 FAIL(1) 而非 ENV(2)，**环境问题被记成资产问题** |
| **S3** | `form2-ui-implementation-plan.md` 的不可逆动作清单＝**空**，理由是"不上传/不提审/不上云" `[D]` | 归类按"外部副作用"划，**"对内不可逆"（删除·覆盖·递归移动）整类不在范围内**；而 `_archive/` 证明项目**已做过**一次删除式退役 |
| **S4** | 介入台账手写在 `human-out-of-loop-execution-audit.md`；`.workbuddy/audit/*.jsonl` 只记机器闸 `[W]` | 全项目阻塞性介入**不可汇总**，"≤2"的判据没有计量器，只能靠人数 |
| **S5** | 三种版本字面并存（`pc-ui/1.0` / `gfig-ui/2.0` / `pc-grid/1.0`），分布在 30 个文件；且条款写"不互相映射" `[W]` | 跨形态每次都要人查；复杂度被转嫁给评审者 |
| **S6** | `technical-debt.md:18` 自述"唯一登记处"，但作用域**限定**为"A 窗复盘 + 形态② plan 回迁"，并明令"不合并为总台账" `[D]` | 重构类债务**无处登记**——不是漏登，是**登记处不接受**（见 §7 对上一轮 N8 的修正） |
| **S7** | `engine/` 目录文件数＝**1**（仅 README），却仍是"引擎自述真源"之一，也被列为待改述项 `[W]` | 无物理载体的真源＝幽灵真源，评审时无法取证 |

## 4. 修正现有实现（逐项落到文件与动作）

**F1 ｜ 闸表数据化，解 S1 + 规划死锁**（改 `tests/precommit_gate.py`）
- 新增 `tests/gate-map.yaml`：每行「交付物 → 命令 → 期望码」。`FULL_CHECKS` 改为读表，删掉写死的三行。
- 旧脚本更名 `verify_pc_ui_legacy.py` 并加 `legacy` 标记，**明确声明不构成 `pc-ui/2.0` 验收**；新契约另立 `verify_pc_ui_v2.py`。
- `hook_mode` 按 staged 路径选轨：改 Skill 资产跑 v2 轨，改小程序跑形态② 轨，改文档跑 lint 轨——避免"改一个文档要跑全部闸"的假阻塞。

**F2 ｜ 把 fail-open 两处改 fail-closed，解边界漏洞**（改 `render.py`）
- `schema_version is None` 现在放行 → 改为抛 `ContractError`（退出码非零）。
- 非法 `size_rule` 现在静默按 9 渲染 → 改为报错并给出合法取值。
- 同步在 `verify.py` 增两条负向用例（"缺版本必须报错""非法 size 必须报错"），使"静默降级"不可能再回归。

**F3 ｜ 契约自包含，解 B4**（改 `contract.json` 与 `SKILL.md`）
- `truth_source` 由绝对路径改为 `spec_version` ＋ `spec_digest`（对规格副本做哈希）；规格副本随 Skill 自带。
- `SKILL.md` 的指针改指 `references/`（Skill 内部），不再指设计仓。
- 验收：断开设计仓目录后，Skill 仍能渲染出同一结果（这就是形态① 自包含判据）。

**F4 ｜ 验收对象去硬编码，解 S2**（改 `verify_pc_ui.py:28`）
- 路径优先级：环境变量 → `tests/manifest` 声明 → 枚举 `~/.workbuddy/skills/` 匹配目录。
- 三态退出码：`0` 断言通过 / `1` 资产不合规 / `2` 环境缺失（找不到安装实例、缺 Node、缺 python）。现在混成一码，会把环境问题记成资产问题。

**F5 ｜ 语义判据移出机检，解 B3 + B2**（改 `verify_pc_ui.py` 与 `CONTRIBUTING.md:10`）
- 脚本只保留**结构类**断言（文件存在、字段计数、schema 版本、键集合、渲染可复算）；"五区块语义""主位是否恰当"这类移入 V 阶段一次性人工裁决，并登记进介入台账。
- `CONTRIBUTING.md:10` 的"FAIL 全部定性"改为"FAIL 必须归入三类并附处置：脚本缺陷 / 资产缺陷 / 环境缺失"，禁"定性后放行"。

**F6 ｜ 不可逆动作登记制，解 B1 + S3**（新增 `docs/design/irreversible-actions.yaml`）
- 两栏：`external`（当前空，理由保留原文）与 `internal`（删除、覆盖、递归移动——**必须先补全**，因为 `_archive/` 证明已发生过）。
- 每项字段：`id / class / scope（路径白名单）/ snapshot_required / approver / expires_minutes`。
- 删除类脚本 MUST 引用条目 `id`，未登记即拒跑。审批记录走 `.workbuddy/audit/approvals/`（`proposal.json` ＋ `approval.json`，含 `proposal_hash`、`expires_at`、`decision`）。

**F7 ｜ 介入计量器，解 S4**（新增 `tests/interventions.py`）
- 数据源：`.workbuddy/audit/*.jsonl` ＋ 显式"等待态"标记 ＋ `git log` 时间线。
- 输出：`interventions: N (blocking)`；> 2 直接非零退出，并把本次计数写回 `human-out-of-loop-execution-audit.md` 的台账行（人不再手写台账）。

**F8 ｜ 幽灵真源处置，解 S7**（`engine/`）
- 二选一：落实际资产（`scripts/` 或 `references/`），或把 README 改为"本目录仅为历史说明，无运行时载体"并从真源叙事中摘除。**留着"自称真源却无载体"是最坏状态。**

**F9 ｜ 契约版本表，解 S5**
- 新增 `docs/design/contract-versions.md`：版本 / 载体路径 / 状态（active·superseded·parallel）/ 映射规则 / 退役日期。`pc-ui-contract.md` 的"不互相映射"改为"映射规则见本表"，把禁令升级为可查的规则。

**F10 ｜ 债务登记扩作用域，解 S6**（改 `technical-debt.md` 的维护约定）
- 把作用域从"A 窗复盘 + 形态②"扩为"项目侧全部未完成项"，并保留"已有归属者只持指针、不复制条目"的防双源条款。

## 5. 落地实现规范方向（可机检的十条）

原则落到实现，需要**能被脚本判定的句子**。建议以下十条作为实现规范（`IMP`）主干：

| ID | 条款 | 机检方式 |
|---|---|---|
| **IMP-01** | 契约版本单一声明：`contract.json` 只含 `schema_version` ＋ `spec_digest`，**MUST NOT 含外部绝对路径** | 扫 `truth_source` 是否为路径形态；`spec_digest` 与规格副本哈希比对 |
| **IMP-02** | 退出码四态：`0` 通过 / `1` 断言失败 / `2` 环境缺失 / `3` 待人工裁决；**MUST NOT 用默认值吞掉非法输入** | 对每个脚本注入三类非法输入，看码是否落在预期态 |
| **IMP-03** | 闸表数据化：每个交付物有且仅有一道闸，闸表可枚举，禁写死命令 | `gate-map.yaml` 的交付物集合 ⊇ 仓内交付物目录集合 |
| **IMP-04** | 不可逆动作登记制：未登记条目 `id` 的删除/覆盖调用一律拒跑 | 静态扫"删除/覆盖"调用点是否带 `id` |
| **IMP-05** | 审批记录机读：`proposal.json` ＋ `approval.json` 双件，`proposal_hash` 一致才可 `executed` | 对审批目录做一致性检查（缺件、哈希不符、过期均判失败） |
| **IMP-06** | 介入计量：阻塞式人机往返自动计数，≤2 为合格；计量器与台账同源 | 跑 `interventions.py`，与台账行比对 |
| **IMP-07** | 术语单一：正文只用 `FR-xx` / 阶段名（P/E/V）；外部缩写（`HOTL`/`HIC`/`HOOTL`）**只允许在术语表出现** | grep 外部缩写，命中处必须在术语表文件内 |
| **IMP-08** | 退役即归档：标 `superseded` ＋ 归档 ＋ INDEX 同步 ＋ 悬空链接 0，四步一条命令 | 退役脚本 DRY-RUN 输出四步是否全绿 |
| **IMP-09** | 语义与结构分离：机检只判结构与计数，语义结论只在 V 阶段一次性裁决 | 审脚本断言类型（禁用"文本包含即语义正确"式断言） |
| **IMP-10** | 边界声明前置：每个验收脚本头部必须写"本脚本不判什么" | 扫脚本 docstring 是否含否定式边界句 |

**为什么是这十条**：它们正好覆盖现有实现的四个空洞（无闸表、无审批记录、无计量器、无版本表）和三条已经写反的地方（fail-open、语义冒充机检、"FAIL 定性放行"）。每一条都有机检手段，不是口号。

## 6. 优先级

1. **P0 先修三处"写反了的"**：F2（fail-open → fail-closed）、F5（语义移出机检）、F1（闸表化，解死锁）。这三处不改，后面加什么都建立在不稳的地基上。
2. **P0 再补两件"没有的执行器"**：F6（不可逆动作登记 + 审批记录）、F7（介入计量器）。这两件是 `HIC` 与 `HOTL` 基线在实现层的唯一载体。
3. **P1**：F3（契约自包含）、F4（去硬编码）、F9（版本表）、F10（债务扩域）。
4. **P2**：F8（`engine/` 处置）、`IMP-08` 退役脚本化。

## 7. 边界与澄清

- **对上一轮 `N8` 的修正（重要）**：上一轮判"U1–U12 与 G2 项未登记进唯一登记处"偏简单。实测 `technical-debt.md` 的**作用域被明确定为"A 窗复盘 + 形态② plan 回迁"，且明令"不合并为总台账"** `[D]`。所以准确表述是：**登记处本身不接受这批项**，需先扩作用域（F10），否则登进去就违反它自己的维护约定。这是"规范自锁"，比"漏登"更麻烦。
- **未实跑的部分**：`render.py` / `verify.py` 的改法基于读码与既有实跑结果（`verify.py` 12/12 PASS），本轮**未修改任何 FOGGY 文件**、未实跑改动后脚本。修正方案是建议稿，落地前须逐条回归。
- **未审的部分**：`miniprogram/` 的运行时行为（只做了静态阅读与既有 `verify_form2_ui.py` 结论复用）；外部源树（XT）的实现细节（不在本仓，且规划层已另行处理）。
- **零写入声明**：本轮只新增本审计件与 `INDEX.md` 计数，未改任何脚本、契约、模板、夹具、小程序代码，未触碰 `_archive/` 与 `.workbuddy/` 下的留痕。
