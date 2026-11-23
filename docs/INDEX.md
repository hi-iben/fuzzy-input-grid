---
title: docs 目录资产索引（K2）
id: fuzzy-input-grid-docs-index
type: reference
asset_class: doc
domain: asset-governance
status: active
level: v1.0
version: 1.1.0
language: zh-CN
owner: ben
updated_at: 2026-11-20
tags: [索引, K2, 资产台账, docs]
---

# docs 目录资产索引

> **结论前置**：本索引登记 `docs/` 下全部 Markdown 资产，满足 K2「活跃目录落盘必索引」。索引条目数 MUST ≥ 目录内 `.md` 资产数；新增 `.md` MUST 同步补登，MUST NOT 留悬空链接。

## 一、索引台账

| # | 路径（相对 `docs/`） | 用途 | 档位 / 状态 |
|---|---|---|---|
| 1 | `INDEX.md` | 本目录资产索引（本文件） | reference / active |
| 2 | `decisions/ADR-001-license-posture.md` | 许可姿态决策 + 公开切换 runbook（仓内唯一权威源） | decision / accepted |
| 3 | `design/concept-model.md` | 项目概念模型：实体·角色·关系·边界·实例化 | design / draft |
| 4 | `design/gficp-abstraction-model.md` | GFICP 引擎方法抽象（三层解构） | report（迁移存量） |
| 5 | `compliance/SUBMISSION-TEXT-CHECKLIST.md` | 小程序报名与提审文本清单及覆盖度（四份缺口判据真值源） | report / draft |
| 6 | `compliance/filing.md` | 备案文本 · 结构模板与取证台账 | guide / draft |
| 7 | `compliance/privacy.md` | 用户隐私保护指引 · 字段清单模板与降级浏览声明 | guide / draft |
| 8 | `compliance/ai-category.md` | AI 类目专属文本 · 落地模板草案 | guide / draft |
| 9 | `compliance/submission.md` | 提审交付文本 · 字段写法模板与自检清单 | guide / draft |
| 10 | `research/c5-eval-item-C.md` | C5 沉淀评估 Item C（案例库沉淀） | report（迁移存量） |
| 11 | `research/context-analysis-2026-08-26.md` | 历史对话脉络深度剖析（含 INSTANCE.md 沿革） | report（迁移存量） |
| 12 | `research/gficp-search-benchmark.md` | GFICP 组件级可比集检索与对比报告 V2 | report（迁移存量） |
| 13 | `research/gficp-search-eval.md` | GFICP 搜索方法诊断与多维元评估 | report（迁移存量） |
| 14 | `research/external/ext-benchmark-fix-adjudication-eval.md` | 存在性裁决任务多维评估 V1 | report（迁移存量） |
| 15 | `research/external/ext-benchmark-fix-priority-eval.md` | 存在性裁决节点多维评估 V2 | report（迁移存量） |
| 16 | `research/external/ext-benchmark-fix-retrieval-eval.md` | 存在性裁决节点多维评估 V3 | report（迁移存量） |
| 17 | `research/external/ext-benchmark-fix-selfsearch.md` | ext-benchmark-fix 框架级狗食自检索 | report（迁移存量） |
| 18 | `P0-CLOSEOUT-EVIDENCE.md` | P0 闭口复核证据包（lint / 扫描 / 取证 / 核验 / 剩余清单） | report / active |
| 19 | `design/miniprogram-ui-spec.md` | 前端 UI 可开发规范 **v1.0.0**（形态②规格唯一真源；v1.0.0 回写单卡结果视图／缩略导航／独立输入视图与视觉 token，§三/§四 4.1/§八 REQ-11～13；4.1 为「是什么」唯一落点，plan §10 只持指针；形态① 现行 `pc-ui/2.0` 见文首订正注） | spec / active |
| 20 | `decisions/ADR-002-pc-skill-asset-placement.md` | 形态① 落点决策 **v1.2.0**（落点决策不变；v1.2.0 订正：现行 `pc-ui/2.0`、字段真源在运行时；§五 `pc-ui/1.0` 为历史） | decision / accepted |
| 21 | `design/pc-ui-contract.md` | PC 端九宫格契约 **`pc-ui/2.0`** 规格镜像/决策记录 v2.0.0（33 键含 `FALLBACK_OPTIONS`、单格互斥、兜底选项集、fail-closed）；**字段真源＝运行时 `contract.json`**（D1 选 A 收口 2026-11-18） | spec / active |
| 22 | `design/asset-pointer-inventory.md` | GFICP 真值源指针全量台账（12 处路径字面；A 类 6 处已按 D6 标注契约换版） | reference / active |
| 23 | `design/pc-ui-primary-scheme.md` | PC 端九宫格**主位与方案组规格**（M-09）：3 列 × N 行、轴向定向 R1–R3、量化三档、主备语义、公理映射；`pc-ui/2.0` 增补规格（D1 后口径） | spec / active |
| 24 | `technical-debt.md` | 项目侧**技术债务唯一登记处**（TD-01 渲染过程可复现性／TD-02 A 窗产物形态）；含 `work-mgmt` 退役冻结后管理层通道关闭的口径订正 | reference / active |
| 25 | `design/form2-ui-implementation-plan.md` | 形态②（移动端／小程序）**运行实例与本地云函数落地实现计划 v2.9.0（active）**：三段任务 T1/T2/T3、§2.3 入口闸已冻结、D3 直连 API（key 注入）、S4–S6、D1 closed、**Agent 可执行任务全量落地**（S4 新口径/FR-16 六块/上传后 E2E 可执行部分/输入页/派生真源/H1）、八道门禁全绿、两闸不变量见 §9.12（闸1 入口闸＋闸2 全量完成 Agent 任务≈plan 可归档/删除；人工验收非闸）、当前态唯一表见 §9.11、UI 规格真源见 spec v1.0.0 | spec / active |
| 26 | `design/human-out-of-loop-tripartite-contract.md` | **人退出执行链路总纲 v1.1.0（单一真源）**：学术工程定位（HOTL+HIC／科学依据）＋三面契约架构（控制面/执行面/证据面）＋三份交接契约＋落地路线＋验收底线八条＋§七裁决边界条款＋§八落点规则；六块承重墙持指针到 MVP 方案，FR 条款锚在 framework。BR-01 归档件 `human-out-of-loop-instantiation.md` 已消费并移出活跃目录 | spec / active |
| 27 | `design/human-out-of-loop-execution-audit.md` | **执行复盘与审计件**：影响面量化、根因链、已执行纠正机制、**人工介入点台账（剩余 ≤ 1）**；MUST NOT 以报告代替执行 | report / active |
| 28 | `design/human-out-of-loop-framework.md` | **FR-01～17 条款锚 v1.3.0（active，机制表述已降为指针）**：P/E/V 阶段契约、四类归口、正向设计、事件驱动的**编号锚**保留可达；机制表述唯一真源已迁至 `design/human-out-of-loop-tripartite-contract.md`（第 26 项），本件不复制三面/学术内容；缺口与归属唯一真源 | spec / active |
| 29 | `design/人退出执行链路的 MVP 方案.md` | **系统实现层承重墙（ben 原文）**：持久化审批状态机、不可逆点闸门、`proposal_hash` 版本绑定、不可变快照＋Revalidate、超时 fail-closed、不持等待终端；有不可逆动作者 MUST 采用 | spec / active |
| 30 | `audit/refactor-six-baseline-review-20261116.md` | **重构六基准执行复核（审计件）**：六项基准逐项进展判定、17 条问题按阻断/高/中/低分级、15 项未完成事项与可执行下一步、实跑证据与边界声明 | report / active |
| 31 | `audit/refactor-planning-coverage-review-20261116.md` | **重构方案规划覆盖复核（审计件）**：六项规划覆盖判定、20 条规划缺口/口径冲突分级、**规范符合性 10 条对照（FR-16/FR-17/入口闸/承重墙/介入计量）**、18 项补齐动作（含验收脚本换轨、P 阶段入口闸、不可逆动作接入承重墙） | report / active |
| 32 | `audit/implementation-norm-gap-20261116.md` | **现有实现与人机边界原则差距复核**：五类资产盘点（规则/记忆/案例/工具/设计稿）、5 项边界错置 + 7 项范围缺口、10 项修正动作（F1–F10）、可机检落地规范十条（IMP-01～IMP-10） | report / active |
| 33 | `audit/remediation-register-20261116.md` | **重构整改任务登记表（已作废执行序）**：三份审计合并去重为 21 项任务、依赖与裁定点；保留证据与判据，波次执行形态被规划本体取代 | report / **superseded** |
| 34 | `audit/xt-test-inventory-20261116.md` | **外部源树 26 测试文件清单与阶段定位**：26 文件 / 621 用例逐项能力归属（C1–C9）、A/B/C/D 四类复用判定、阻塞与可证伪性分级（L0/L1/L2）；v1.1.0 订正为"判据边界底稿" | report / active |
| 35 | `design/refactor-plan-20261117.md` | **FOGGY 重构规划 v2（规划本体，仅交付形态 ①自包含 Skill）**：一次性入口闸（四项必然裁决 ＋ 人机边界 ＋ 冻结/撤销）＋ 20 项模块清册（R 复用 7 / B 自建 10 / M 改机制 5）＋ 三段连续执行 ＋ 后段测试三层 ＋ 系统环境并入入口裁决；②小程序另立 Plan | plan / active |
| 36 | `audit/refactor-stage-a-record-20261117.md` | **段 A 执行记录**：旧版快照（7 件 ＋ SHA256 清单）／复用 12 件逐字粘贴 76,437B／四项机制改造 ＋ fail-closed／`verify.py` 16/16 PASS／隔离目录渲染实证 19,407B／四项未闭环 | report / active |
| 37 | `audit/refactor-stage-b-record-20261117.md` | **段 B 执行记录**：环境裁决第 1 项本轮成立（源树外 venv ＋ 四包）／`scripts/` 十项自建（B0 基座 ＋ B1–B9）／判据可执行化 `selftest` 10/10／`verify.py` S17 接入后 17/17／修掉两个真缺陷／四项未闭环 | report / active |
| 38 | `audit/refactor-stage-c-evidence-20261117.md` | **段 C 证据包**：四层测试 D1 74 ＋ D2 13 ＋ D3 9 ＋ 真实输入 6 ＝ 102 全绿／D2 四场景／D3 旧版对新版九项对照／**5 条真实输入对照（覆盖 6·9·12 三档；新版 5/5 通过、旧版 5/5 拒渲染、差异只落选项格位）**／真实输入打出并修掉两个缺陷（原文长度阈值、必填不认档位）／覆盖对照表 | report / active |
| 39 | `design/refactor-v-verdict-20261117.md` | **V 段终验材料与裁决表**：六项必然裁决（范围／四项机制／四条红线／机检可复现／未闭环如实／形态②是否开工）＋ E2E 分层（结构已证、真实输入已证 5 条并标注覆盖边界）＋ 5 条真实输入结果表 ＋ **裁决已落（2026-11-17）：批准、附覆盖边界限定；形态 ② 暂不开** ＋ 回滚与撤销 ＋ 45 件字节基线 | plan / active |
| 40 | `design/form2-runtime-architecture.md` | **T1 目标架构 v1.0.0（active）**：五类源登记、L0–L4 分层、11 行真值源矩阵（单 owner）、8 条跨层接口方向、FOGGY 与小程序两个运行实例及 SUT 缺口、D1–D5 已知漂移、7 条红线 | design / active |
| 41 | `design/form2-module-organization.md` | **T2 模块组织 v1.0.0（active）**：M1–M8＋C1 模块清册、8 条边无环 DAG、运行与数据流、共享契约、8 类失败边界、B1–B12 边界问题、D1 四步收口闸＋五项判据 | design / active |
| 42 | `design/form2-s5-sut-comparison.md` | **S5 本地 SUT 与对标记录 v1.0.0**：三类被测对象实跑矩阵、FOGGY 缺口对照、真实输入 5 条指针（Stage C）、设备侧/S6 边界 | report / active |
| 43 | `audit/precommit-governance-20261118.md` | **提交前 Git 治理前序工作报告 v1.0.0**：local-git-toolchain 契约 instance 核对、双闸实跑证据、42→43 项资产准入归类与建议提交分组、3 项待 ben 决定缺口 | report / active |
| 44 | `decisions/ADR-003-form2-ui-view-decision.md` | **形态② UI 改造决策 v1.0.0**（轻量 ADR）：单卡＋九格导航／独立输入视图／补齐视觉层的「为什么」——七维评估矩阵、四替代方案比选、分端差异化理由、三条门槛自证；「是什么」以 `design/miniprogram-ui-spec.md` §四 4.1／§八为唯一真源（2026-11-19 C1 订正） | decision / accepted |
| 45 | `design/cloudbase-agent-execution-plan.md` | **CloudBase 全链路 Agent 执行方案 v1.0.0（工具参考）**：修正「物理上传 Agent 无法执行」——云函数上传/部署经 MCP 可做；账号授权是前置依赖非闸；工具分层表＋执行顺序＋FR-16 审批约束；实测 `queryEnv`→`user not exist` 阻塞如实登记 | spec / active |
| 46 | `handoff/cloudbase-generate-work-package.md` | **CloudBase generate 最小部署工作包 v1.0.0**：把聊天回执升级为可交接执行物；含范围边界、前置条件、幂等判定、仅 generate 部署命令、只读复测、失败处理与证据模板；当前状态快照为 2026-11-20 已同步 | runbook / active |
| 47 | `design/微信小程序 + CloudBase 后台 · AI 构建规范.md` | **微信小程序 + CloudBase 后台 · AI 构建规范 v3.2.0（superseded，2026-11-23）**：面向 AI 编码 Agent 的构建规范（电商绑定版原件，正文保留不回改）；已被解耦重构取代——通用本体 v4.0 与电商实例包迁至平台级技能 `mp-cloudbase-build-spec`（spec-v4.md ＋ instances/ecommerce.md ＋ 解耦纯度机检），本件仅作历史留档持指针 | spec / superseded |
| 48 | `audit/b-window-review-v32-decoupling-20261123.md` | **B 窗独立复核报告 v1.0.0**：对 A 窗 v3.2 解耦通用化与专家包平替评估输出的逐条磁盘实测复核；11 项声明判定为 8 证实／3 证伪，列出 8 项未完成必备事项与对应正向设计方案；审计件，不改变任何资产状态 | audit / active |

## 二、计数与覆盖

- 登记条目：**48**；`docs/` 下 `.md` 资产：**48**（含本索引）。
- 判据：`find docs -type f -name "*.md" | wc -l` = 48，索引条目数 ≥ 48，K2 通过；机检见 `tests/lint_docs.py` L03 与 `tests/verify_pc_ui.py`（A1–A7 双轨）。
- 第 47 项为 **2026-11-23 B 窗复核补登**：`design/微信小程序 + CloudBase 后台 · AI 构建规范.md`（v3.2.0，spec / active）为独立成篇的构建规范资产，此前未登记导致 L03 计数不一致（声明 46 / 实测 47），已补登；登记后计数 46→47。**同日 superseded 订正**：ben 三项裁决（平台级托管／纯度门禁入骨架／吸收合并）后，通用本体升 v4.0 迁平台级技能 `mp-cloudbase-build-spec`，本件转 `spec / superseded` 仅作历史留档。
- 第 48 项为 **2026-11-23 B 窗复核补登**：`audit/b-window-review-v32-decoupling-20261123.md` 为审计件，只记录核查结论与证据，不改变设计真源与任何实现；登记后计数 47→48。
- `pc-grid/1.0` 规格与 12 键切片资产已整体移入 `_archive/20261110-pc-grid-v070/`（标 `superseded`），**不属于本索引管辖范围**；`tests/` 下验证与证据资产由 `tests/INDEX.md` 独立登记。第 21 项为替换登记，非新增计数。
- 第 19 项为 2026-11-10 UI 规范新增补登；K0 准入闸对目标目录 `design/` 报「无索引归属」属启发式误报（仅扫同级目录，未识别上级本索引），按单一事实源纪律**补登本台账，MUST NOT 新建 `design/INDEX.md` 造成双源**。
- 第 6–9 项为 **P2 触发的 K2 增量补登**（四份合规文档）；第 18 项为 P0 复核阶段新增资产的补登，均非回改错误。
- 第 30 项为 **2026-11-16 重构复核补登**：审计件只记录核查结论与建议，不改变 FOGGY、外部框架源树与 `miniprogram/` 的任何状态；其外部过程件（含唯一真源与执行规格）仍位于待迁出的外部目录，迁出后须按 K2 补登并复核计数。
- 第 40 项为 **2026-11-18 T1 补登**：`design/form2-runtime-architecture.md` 为 T1 段产出，只做源分型与目标架构，不含实现；登记后计数 39→40。
- 第 41 项为 **2026-11-18 T2 补登**：`design/form2-module-organization.md` 为 T2 段产出，只做模块组织与边界，不含实现；登记后计数 40→41。
- 第 42 项为 **2026-11-18 S5 补登**：`design/form2-s5-sut-comparison.md` 为 T3/S5 对标记录，只记实跑证据与 FOGGY 缺口对照，不含实现；登记后计数 41→42。
- 第 43 项为 **2026-11-18 提交前治理补登**：`audit/precommit-governance-20261118.md` 为提交前前序工作报告，只记技能遵循核对与资产归类，不含实现；登记后计数 42→43。
- 第 44 项为 **2026-11-18 ADR 补登**：`decisions/ADR-003-form2-ui-view-decision.md` 为 UI 改造「为什么」的轻量决策档，「是什么」真源已按 C1 回写 `design/miniprogram-ui-spec.md` §四 4.1／§八（2026-11-19 订正）；登记后计数 43→44。
- 第 46 项为 **2026-11-20 CloudBase 工作包补登**：`handoff/cloudbase-generate-work-package.md` 是跨 Agent 平台交接的执行 runbook，只定义流程与判据，不改变设计真源；登记后计数 45→46。
- 迁移存量文档（第 4、10–17 项）**正文与 frontmatter 不改**；P3 仅按 D 类迁移约定给 `research/external/` 4 篇补文首真值源指针（正文零改动，已逐篇校验）。P0 `CMP_DIFF=0` 为迁移时点历史结论，此后不适用于这 4 篇。
- **P3 交叉引用状态**：`compliance/` 四份由「规划」改为「已落位」（台账第 6–9 项）；仓外初始化方案按 G1-B 不迁仓、不代改，仓内以本索引为唯一状态源。
- **P3 链接校验（2026-11-09）**：全仓 markdown 相对链接 **21 条 / 悬空 0**；反引号路径 76 条中，11 条为 `文件:行号` 证据引用、1 条为 `context-analysis-2026-08-26.md:156` 的历史备选路径（非资产指针），**真实资产指针悬空 0**。`engine/` 由 `engine/README.md` 入库，指针在提交内可达。

## 三、维护约定

- 新增 / 移除 `docs/` 下 `.md` 时 MUST 同步更新本台账并复核计数（机检：`tests/lint_docs.py` L03）。
- 本索引只登记路径、用途与档位；**真值源指针标注与全仓链接校验已于 P3 完成**（见 §二第 56 行 / `docs/P0-CLOSEOUT-EVIDENCE.md`），v0.6.0 遗留的「属 P3 待办」表述已作废。指针全量清单见 `design/asset-pointer-inventory.md`；`tests/` 资产见 `tests/INDEX.md`。
- 章节引用一律写「（见 §x.x）」，MUST NOT 写「（§数字）」；提交前 MUST 跑 `python tests/lint_docs.py`（L02 对本轮治理范围零容忍，存量豁免清单在脚本内显式登记）。
