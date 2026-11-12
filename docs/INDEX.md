---
title: docs 目录资产索引（K2）
id: fuzzy-input-grid-docs-index
type: reference
asset_class: doc
domain: asset-governance
status: active
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-10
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
| 19 | `design/miniprogram-ui-spec.md` | 前端 UI 可开发规范 **v0.9.0**（形态②小程序规格；四层解耦与 A1–A7 判据已按 `pc-ui/1.0` 修订） | spec / draft |
| 20 | `decisions/ADR-002-pc-skill-asset-placement.md` | 形态① 落点决策 **v1.1.0**（§五补充条款：D6 留壳换芯、契约换版 `pc-ui/1.0`、指针标注） | decision / accepted |
| 21 | `design/pc-ui-contract.md` | PC 端九宫格契约 **`pc-ui/1.0`**（32 键、五区块、3 列 × N 行主备结构、`content_form` 形态机检、`trusted_html` 安全判据）；**唯一现行规格真值源** | spec / active |
| 22 | `design/asset-pointer-inventory.md` | GFICP 真值源指针全量台账（12 处路径字面；A 类 6 处已按 D6 标注契约换版） | reference / active |
| 23 | `design/pc-ui-primary-scheme.md` | PC 端九宫格**主位与方案组规格**（M-09）：3 列 × N 行、轴向定向 R1–R3、量化三档、主备语义、公理映射；`pc-ui/1.0` 增补规格 | spec / active |
| 24 | `technical-debt.md` | 项目侧**技术债务唯一登记处**（TD-01 渲染过程可复现性／TD-02 A 窗产物形态）；含 `work-mgmt` 退役冻结后管理层通道关闭的口径订正 | reference / active |
| 25 | `design/form2-ui-implementation-plan.md` | 形态②（移动端／小程序）前端 UI **落地实现计划 v1.3.0（active）**：三件裁定留痕、G0–G2 闸门全释放、S2 工程落 `miniprogram/` 并收口、**§2.2 P 阶段入口闸契约（含不可逆动作清单＝空）**、S0–S4 阶段、REQ 验收指针 | spec / active |
| 26 | `design/human-out-of-loop-instantiation.md` | **「人退出执行链路」实例化规范 v3.3.0（个人内测 · 入口已冻结）**：一方案一个入口闸、交最终成品；4 项冻结、D3 `scope-excluded`、扫码非闸；订正微信开发者工具已装（Stable 2.02.2609250）、**基础库下限按机器可裁直取 `2.20.0` 并写入工程配置**、S3 验收清单落工作目录、钩子接入 FIG-001；执行偏差与根因见第 27 项 | spec / active |
| 27 | `design/human-out-of-loop-execution-audit.md` | **执行复盘与审计件**：影响面量化、根因链、已执行纠正机制、**人工介入点台账（剩余 ≤ 1）**；MUST NOT 以报告代替执行 | report / active |
| 28 | `design/human-out-of-loop-framework.md` | **「人退出执行链路」通用框架（跨项目复用模板）**：三层框架 ＋ P/E/V 阶段契约 ＋ **正向设计优先** ＋ 事件驱动自动执行 ＋ **FR-16／FR-17 不可逆动作走持久化异步审批** ＋ 移植 4 步；缺口与归属唯一真源 | spec / active |
| 29 | `design/人退出执行链路的 MVP 方案.md` | **系统实现层承重墙（ben 原文）**：持久化审批状态机、不可逆点闸门、`proposal_hash` 版本绑定、不可变快照＋Revalidate、超时 fail-closed、不持等待终端；有不可逆动作者 MUST 采用 | spec / active |

## 二、计数与覆盖

- 登记条目：**29**；`docs/` 下 `.md` 资产：**29**（含本索引）。
- 判据：`find docs -type f -name "*.md" | wc -l` = 29，索引条目数 ≥ 29，K2 通过；机检见 `tests/lint_docs.py` L03 与 `tests/verify_pc_ui.py`（A1–A7 双轨）。
- `pc-grid/1.0` 规格与 12 键切片资产已整体移入 `_archive/20261110-pc-grid-v070/`（标 `superseded`），**不属于本索引管辖范围**；`tests/` 下验证与证据资产由 `tests/INDEX.md` 独立登记。第 21 项为替换登记，非新增计数。
- 第 19 项为 2026-11-10 UI 规范新增补登；K0 准入闸对目标目录 `design/` 报「无索引归属」属启发式误报（仅扫同级目录，未识别上级本索引），按单一事实源纪律**补登本台账，MUST NOT 新建 `design/INDEX.md` 造成双源**。
- 第 6–9 项为 **P2 触发的 K2 增量补登**（四份合规文档）；第 18 项为 P0 复核阶段新增资产的补登，均非回改错误。
- 迁移存量文档（第 4、10–17 项）**正文与 frontmatter 不改**；P3 仅按 D 类迁移约定给 `research/external/` 4 篇补文首真值源指针（正文零改动，已逐篇校验）。P0 `CMP_DIFF=0` 为迁移时点历史结论，此后不适用于这 4 篇。
- **P3 交叉引用状态**：`compliance/` 四份由「规划」改为「已落位」（台账第 6–9 项）；仓外初始化方案按 G1-B 不迁仓、不代改，仓内以本索引为唯一状态源。
- **P3 链接校验（2026-11-09）**：全仓 markdown 相对链接 **21 条 / 悬空 0**；反引号路径 76 条中，11 条为 `文件:行号` 证据引用、1 条为 `context-analysis-2026-08-26.md:156` 的历史备选路径（非资产指针），**真实资产指针悬空 0**。`engine/` 由 `engine/README.md` 入库，指针在提交内可达。

## 三、维护约定

- 新增 / 移除 `docs/` 下 `.md` 时 MUST 同步更新本台账并复核计数（机检：`tests/lint_docs.py` L03）。
- 本索引只登记路径、用途与档位；**真值源指针标注与全仓链接校验已于 P3 完成**（见 §二第 56 行 / `docs/P0-CLOSEOUT-EVIDENCE.md`），v0.6.0 遗留的「属 P3 待办」表述已作废。指针全量清单见 `design/asset-pointer-inventory.md`；`tests/` 资产见 `tests/INDEX.md`。
- 章节引用一律写「（见 §x.x）」，MUST NOT 写「（§数字）」；提交前 MUST 跑 `python tests/lint_docs.py`（L02 对本轮治理范围零容忍，存量豁免清单在脚本内显式登记）。
