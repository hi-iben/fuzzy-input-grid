---
title: 验收明细（U 轨 11/11、R 轨 5 项定性 FAIL、技能自检 12/12、双 lint 0 ERROR）
id: fig-evidence-a1-a7
type: report
asset_class: doc
domain: asset-governance
status: active
level: v1.0
version: 1.1.0
language: zh-CN
owner: ben
updated_at: 2026-11-11
tags: [证据, A1-A7, 双轨验收, 判据修订, M-09, 主备结构]
---


对象：`C:/Users/ben/.workbuddy/skills/foggy-requirement-disambiguator`（8 件，实际在场 8 件：README.md, SKILL.md, contract.json, render-example.html, render.py, template.html, variables-example.json, verify.py）

> 复跑命令：`python tests/verify_pc_ui.py`。本文件由该命令生成，勿手改。
> **不得用 Skill 自带 `verify.py` 的 12/12 代判**：轨道 R 与原判据如实报 FAIL，并逐项定性「判据需修订」/「实现需返工」；轨道 U 为修订后现行验收。

## 轨道 R · 原 v0.7.0 A1–A7 判据（如实报不通过）

| ID | 判据 | 结果 | 实测明细 | 定性 |
|---|---|---|---|---|
| A1 | 契约独立成文，12 键 + 三向无交叉白名单 | **FAIL** | 实测 32 键，前缀=['C', 'COL', 'DEFAULT', 'DIAGNOSIS', 'FALLBACK', 'FUZZY', 'GRID', 'GUIDE', 'RAW', 'RISK', 'ROW', 'UPDATED']，schema=pc-ui/1.0 | 判据需修订 |
| A2 | 模板 12 键、无旧 5 区块、无旧 38 键、零成品内容 | **FAIL** | 实测模板活占位符 32 个；区块数=3；含 GUIDE_TABLE=True | 判据需修订（M-03 裁定：判据对象已换版，非实现需返工） |
| A3 | SCHEMA 换 12 键、显隐规则已退役、--schema 与 A1 一致 | **FAIL** | --schema 输出 32 键；渲染器仍实现显隐=True | 判据需修订（M-03 裁定：判据对象已换版，非实现需返工） |
| A4 | 同一模板换数据 → 输出随之改变 | **PASS** | 两份 HTML 字符数 10317/10300，UTF-8 字节数 15934/15917，差异仅落 C_B1 位；产物锚 tests/evidence/pc-ui-a.html / pc-ui-b.html | — |
| A5 | 流程文件无旧 38 键 / 旧 5 区块残留 | **FAIL** | SKILL.md 明写五区块=True、38 键=False | 判据需修订（M-03 裁定：判据对象已换版，非实现需返工） |
| A6 | 6 份硬编码页登记为规划参考、不进运行时链路 | **PASS** | fixtures 实测 6 份 HTML；渲染器源码无 fixtures 读取；规格声明「规划与实现参考」 | — |
| A7 | 全部值转义、残留占位符 0、漏填告警、确定性 | **FAIL** | 契约含 trusted_html 白名单=True；残留占位符=∅ | 判据需修订 |

## 轨道 U · 修订后 pc-ui/1.0 判据 U1–U11（现行；U8=M-09、U9=分层、U10=悬空占位符、U11=A4′）

| ID | 判据 | 结果 | 实测明细 | 定性 |
|---|---|---|---|---|
| U1 | 唯一 schema_version=pc-ui/1.0，32 键，单向派生真值源 | **PASS** | schema=pc-ui/1.0 键数=32 truth_source=True | — |
| U2 | 模板 32 活占位符 == 契约键集合，无成品内容 | **PASS** | 模板 32 键，契约 32 键，差集=∅ | — |
| U3 | --schema 与契约逐键一致；显隐改由 CSS class 驱动（模板与渲染器无 COL_4_VISIBLE） | **PASS** | --schema RC=0，输出 32 键；渲染器无该变量=True，模板无该占位符=True | — |
| U4 | 改数据改变页面且差异仅落被改占位符位 | **PASS** | 两份 HTML 字符数 10317/10300，UTF-8 字节数 15934/15917，差异仅落 C_B1 位；产物锚 tests/evidence/pc-ui-a.html / pc-ui-b.html | — |
| U5 | 五区块顺序与基准 h3 实测一致，流程指向新契约 | **PASS** | 输入诊断与模糊量化 > 九宫格成品指令矩阵 > 使用与决策建议 > 兜底自答 > 潜在混沌模糊错误清单及修正建议 | — |
| U6 | 6 份 HTML 为结构逆向来源，不进运行时链路 | **PASS** | fixtures 6 份；渲染器源码无 fixtures 读取；规格声明「规划与实现参考」=True | — |
| U7 | 纯文本全转义 + 白名单拦截 + 残留 0 + 确定性 | **PASS** | 纯文本转义=True，白名单危险标签拦截=True，残留占位符=∅ | — |
| U8 | M-09：3 列 × N 行、size↔行数映射、主备集合、第 4 列无残留、轴向定向 | **PASS** | 可见格数 6/9/12={'6': 6, '9': 9, '12': 12}；与契约 cells_by_size 一致=True；主备集合=True；主+备=3×行数=True；三档均 3 列=True；第 4 列无残留（键已删非 reserved）=True；轴向定向 R1-R3=True；生成范围=只生成可见行=True；class token 全量逆序后格集合不变=True（逆序格数={'6': 6, '9': 9, '12': 12}） | — |
| U9 | 分层：运行时 Skill 只留身份/触发/流程/结构/机制/契约指针/引用，不含设计时考证 | **PASS** | 设计时痕迹命中=∅；SKILL.md 要件缺失=∅；契约要件缺失=∅；近义词黑名单自校验=PASS | — |
| U10 | 无悬空占位符：sections 每段占位符 ⊆ 顶层键集合，且顶层键均被 sections 或元信息覆盖 | **PASS** | sections 悬空=∅；顶层未覆盖=∅；sections 段数=5 | — |
| U11 | A4′：同一数据换模板 → 输出随之改变 | **PASS** | 变体模板字符数 10330 vs 基准 10317，输出不同=True，残留占位符=∅；产物锚 tests/evidence/pc-ui-a-variant.html | — |

## 汇总

- 轨道 R：2/7 PASS；FAIL 5 项，全部已定性=True（A1→判据需修订, A2→判据需修订（M-03 裁定：判据对象已换版，非实现需返工）, A3→判据需修订（M-03 裁定：判据对象已换版，非实现需返工）, A5→判据需修订（M-03 裁定：判据对象已换版，非实现需返工）, A7→判据需修订）
- 轨道 U：11/11 PASS，FAIL=∅
- **M-03 完成判据**：A2/A3/A5 在轨道 R 均为 FAIL，**未标已完成**；定性为「判据需修订」（基准由自建 12 键夹具改为仓内 PC UI 逆向的 38 键），非「实现需返工」。轨道 U 全过=True。

