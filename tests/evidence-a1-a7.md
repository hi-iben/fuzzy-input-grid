---
title: 验收明细（U 轨 pc-ui/2.0 门禁、R 轨历史不参与 RC）
id: fig-evidence-a1-a7
type: report
asset_class: doc
domain: asset-governance
status: active
level: v1.0
version: 2.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-18
tags: [证据, A1-A7, 双轨验收, 判据修订, M-09, 主备结构]
---


对象：`C:/Users/ben/.workbuddy/skills/foggy-requirement-disambiguator`（8 件，实际在场 8 件：README.md, SKILL.md, contract.json, render-example.html, render.py, template.html, variables-example.json, verify.py）

> 复跑命令：`python tests/verify_pc_ui.py`。本文件由该命令生成，勿手改。
> **D1 收口（2026-11-18）**：轨道 U 为 `pc-ui/2.0` 现行门禁（运行时 `contract.json` 为真源）；轨道 R 为原判据历史留痕，不参与 RC。不得用 Skill 自带 `verify.py` 代判。

## 轨道 R · 原 v0.7.0 A1–A7 判据（如实报不通过）

| ID | 判据 | 结果 | 实测明细 | 定性 |
|---|---|---|---|---|
| A1 | 契约独立成文，12 键 + 三向无交叉白名单 | **FAIL** | 实测 33 键，前缀=['C', 'COL', 'DEFAULT', 'DIAGNOSIS', 'FALLBACK', 'FUZZY', 'GRID', 'GUIDE', 'RAW', 'RISK', 'ROW', 'UPDATED']，schema=pc-ui/2.0 | 判据需修订 |
| A2 | 模板 12 键、无旧 5 区块、无旧 38 键、零成品内容 | **FAIL** | 实测模板活占位符 33 个；区块数=3；含 GUIDE_TABLE=True | 判据需修订（M-03 裁定：判据对象已换版，非实现需返工） |
| A3 | SCHEMA 换 12 键、显隐规则已退役、--schema 与 A1 一致 | **FAIL** | --schema 输出 33 键；渲染器仍实现显隐=True | 判据需修订（M-03 裁定：判据对象已换版，非实现需返工） |
| A4 | 同一模板换数据 → 输出随之改变 | **PASS** | 两份 HTML 字符数 13192/13175，UTF-8 字节数 19407/19390，差异仅落 C_B1 位；产物锚 tests/evidence/pc-ui-a.html / pc-ui-b.html | — |
| A5 | 流程文件无旧 38 键 / 旧 5 区块残留 | **FAIL** | SKILL.md 明写五区块=True、38 键=False | 判据需修订（M-03 裁定：判据对象已换版，非实现需返工） |
| A6 | 6 份硬编码页登记为规划参考、不进运行时链路 | **PASS** | fixtures 实测 6 份 HTML；渲染器源码无 fixtures 读取；规格声明「规划与实现参考」 | — |
| A7 | 全部值转义、残留占位符 0、漏填告警、确定性 | **FAIL** | 契约含 trusted_html 白名单=True；残留占位符=∅ | 判据需修订 |

## 轨道 U · pc-ui/2.0 判据 U1–U14（现行门禁；U8=档位、U9=分层、U10=悬空、U11=A4′、U12=互斥、U13=兜底选项、U14=fail-closed）

| ID | 判据 | 结果 | 实测明细 | 定性 |
|---|---|---|---|---|
| U1 | 唯一 schema_version=pc-ui/2.0，33 键，字段真源=runtime（规格镜像同步） | **PASS** | schema=pc-ui/2.0 键数=33 真源=runtime | — |
| U2 | 模板 33 活占位符 == 运行时契约键集（含 FALLBACK_OPTIONS） | **PASS** | 模板 33 键，契约 33 键，差集=∅ | — |
| U3 | --schema 与运行时 33 键逐字一致；显隐由 CSS class 驱动 | **PASS** | --schema RC=0，输出 33 键；第4列残留=False | — |
| U4 | 改数据改变页面且差异仅落被改占位符位 | **PASS** | 两份 HTML 字符数 13192/13175，UTF-8 字节数 19407/19390，差异仅落 C_B1 位；产物锚 tests/evidence/pc-ui-a.html / pc-ui-b.html | — |
| U5 | 五区块顺序与基准一致；兜底区块含 FALLBACK_OPTIONS | **PASS** | 输入诊断与模糊量化 > 九宫格成品指令矩阵 > 使用与决策建议 > 兜底自答 > 潜在混沌模糊错误清单及修正建议；区块4=FALLBACK_TITLE,FALLBACK_TEXT,FALLBACK_OPTIONS | — |
| U6 | 6 份 HTML 为结构逆向来源，不进运行时链路 | **PASS** | fixtures 6 份；渲染器源码无 fixtures 读取=True | — |
| U7 | 纯文本全转义 + 白名单拦截 + 残留 0 + 确定性 | **PASS** | 纯文本转义=True，白名单危险标签拦截=True，残留占位符=∅ | — |
| U8 | pc-ui/2.0 M-09：3 列 × N 行、按档位夹具分档核对、主备集合、无第4列残留 | **PASS** | 可见格数 6/9/12={'6': 6, '9': 9, '12': 12}；cells_by_size 一致=True；主备集合=True；主+备=3×行数=True；列恒3=True；第4列无残留=True；轴向=True；生成范围=True；class 逆序后格集合不变=True | — |
| U9 | 分层：运行时 Skill 只留身份/流程/结构/机制/真源声明，不含设计时考证 | **PASS** | 设计时痕迹=∅；SKILL 要件缺失=∅；契约要件缺失=∅；黑名单自校验=PASS | — |
| U10 | 无悬空占位符：sections 占位符 ⊆ 顶层键集，且顶层键均被覆盖 | **PASS** | sections 悬空=∅；顶层未覆盖=∅；sections 段数=5 | — |
| U11 | A4′：同一数据换模板 → 输出随之改变 | **PASS** | 变体模板字符数 11210 vs 基准 13192，输出不同=True，残留占位符=∅；产物锚 tests/evidence/pc-ui-a-variant.html | — |
| U12 | 2.0 单格互斥选项：渲染含 data-mutex=single 互斥组 | **PASS** | 互斥组标记=True；cell-option 条目=True；选项组数=14 | — |
| U13 | 2.0 兜底选项集：非空渲染 + 与正文双空拒绝 | **PASS** | 兜底选项渲染=True；正文与选项双空拒绝=True；契约含 fallback_options=True | — |
| U14 | 2.0 fail-closed：缺版本/旧版本/非法 size/越界/选项不足均非零退出 | **PASS** | 六类拒绝={'missing_version': True, 'old_version': True, 'illegal_size': True, 'scope_overflow': True, 'too_few_options': True} | — |

## 汇总

- 轨道 R：2/7 PASS；FAIL 5 项，全部已定性=True（A1→判据需修订, A2→判据需修订（M-03 裁定：判据对象已换版，非实现需返工）, A3→判据需修订（M-03 裁定：判据对象已换版，非实现需返工）, A5→判据需修订（M-03 裁定：判据对象已换版，非实现需返工）, A7→判据需修订）
- 轨道 U：14/14 PASS，FAIL=∅
- **D1 收口判据**：现行 `schema_version=pc-ui/2.0`、33 键（含 `FALLBACK_OPTIONS`）；轨道 U 全过=True；轨道 R 仅历史。

