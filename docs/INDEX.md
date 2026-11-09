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
updated_at: 2026-11-09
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

## 二、计数与覆盖

- 登记条目：**18**；`docs/` 下 `.md` 资产：**18**（含本索引）。
- 判据：`find docs -type f -name "*.md" | wc -l` = 18，索引条目数 ≥ 18，K2 通过。
- 第 6–9 项为 **P2 触发的 K2 增量补登**（四份合规文档）；第 18 项为 P0 复核阶段新增资产的补登，均非回改错误。
- 迁移存量文档（第 4、10–17 项）**正文与 frontmatter 不改**；P3 仅按 D 类迁移约定给 `research/external/` 4 篇补文首真值源指针（正文零改动，已逐篇校验）。P0 `CMP_DIFF=0` 为迁移时点历史结论，此后不适用于这 4 篇。
- **P3 交叉引用状态**：`compliance/` 四份由「规划」改为「已落位」（台账第 6–9 项）；仓外初始化方案按 G1-B 不迁仓、不代改，仓内以本索引为唯一状态源。
- **P3 链接校验（2026-11-09）**：全仓 markdown 相对链接 **21 条 / 悬空 0**；反引号路径 76 条中，11 条为 `文件:行号` 证据引用、1 条为 `context-analysis-2026-08-26.md:156` 的历史备选路径（非资产指针），**真实资产指针悬空 0**。`engine/` 由 `engine/README.md` 入库，指针在提交内可达。

## 三、维护约定

- 新增 / 移除 `docs/` 下 `.md` 时 MUST 同步更新本台账并复核计数。
- 本索引只登记路径、用途与档位；真值源指针标注、全仓链接校验属 P3 待办，不在本轮范围。
