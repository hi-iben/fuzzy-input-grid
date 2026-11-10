---
title: tests/ 验证资产台账（19 项断言 · V 清单）
id: fig-tests-index
type: reference
asset_class: doc
domain: asset-governance
status: active
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-10
tags: [验证资产, 断言清单, 垂直切片, golden, lint, sha256]
---

# tests/ 验证资产台账

> **结论前置**：本台账登记 `tests/` 下全部验证资产，与 `docs/INDEX.md`（K2，只索引 `docs/` 下 `.md`）**边界互斥、各管一段**。形态① 的验收不靠文档自述，靠 `python tests/verify_pc_grid.py` 的 **19 项断言**与 `python tests/lint_docs.py --snapshot` 的 lint 快照，两者均 zero-dependency、只依赖仓内文件与 Python 标准库。旧「19 项断言全过／17 WARN 基线」因原脚本与清单不在仓内而作废（ADR-002 §二 D5）。

## 一、资产台账

| # | 路径 | 用途 | 性质 |
|---|---|---|---|
| 1 | `tests/INDEX.md` | 本台账（断言清单 + 哈希登记） | 治理 |
| 2 | `tests/verify_pc_grid.py` | 19 项断言执行器，兼 golden 生成（`--update-golden`） | 可执行 |
| 3 | `tests/lint_docs.py` | 最小 lint（L01–L08），`--snapshot` 产出快照 | 可执行 |
| 4 | `tests/lint-output.snapshot.md` | lint 输出快照（确定性，第三方逐字比对） | 证据 |
| 5 | `tests/fixtures/pc-grid/render_pc_grid.py` | `pc-grid/1.0` 机制壳·**测试夹具（派生物，非真值源）** | 夹具 |
| 6 | `tests/fixtures/pc-grid/template.html` | 最小新模板（12 活占位符，无成品内容、无旧 5 区块） | 夹具 |
| 7 | `tests/fixtures/pc-grid/data-a.json` | 数据 A | 夹具 |
| 8 | `tests/fixtures/pc-grid/data-b.json` | 数据 B（仅 `PCG_CELL_5` 与 A 不同，含 5 类危险字符） | 夹具 |
| 9 | `tests/fixtures/pc-grid/golden-a.html` | A 的确定性 golden 产物 | 证据 |
| 10 | `tests/fixtures/pc-grid/golden-b.html` | B 的确定性 golden 产物 | 证据 |
| 11–17 | `tests/fixtures/gficp-*.html`（6 份） | 硬编码 HTML 成品页，**规划与实现参考**；A2「成品文本零命中」比对基线 | 存量 |
| 18 | `tests/fixtures/gficp-dashiju-vars.json` | 旧 30 键变量数据模型（三向无交叉 S3 集合来源） | 存量 |

> fixtures 计数口径：**6 份硬编码 HTML 成品页 + 1 份 30 键变量 JSON = 7 个文件**。原文档曾把 7 个文件全部称为硬编码页，属事实错误，已于 v0.7.0 全文订正。

## 二、19 项断言清单（ID / 期望值 / 取证方式）

| ID | 断言 | 期望 | 取证 |
|---|---|---|---|
| V01 | 契约文档 frontmatter 完整且 active | 12 字段齐 | 读 `pc-grid-contract.md` |
| V02 | ADR-002 accepted 且四项决策齐备 | D-A②/D-B②/D-C②/D-D① 全在 | 读 ADR-002 |
| V03 | `schema_version` 命名空间隔离 | `pc-grid/1.0` ≠ `gfig-ui/2.0` | 读两份数据 + 契约 |
| V04 | 三向无交叉① | `K ∩ (S2∪S3) = ∅`（S2=38、S3=30 实测） | 集合运算 |
| V05 | 三向无交叉② | `K∩S1=∅` 且业务字段名∩三集合=∅ | 集合运算 |
| V06 | 命名空间前缀 | 12 键全 `PCG_` 且无重复 | 集合运算 |
| V07 | `--schema` 与契约一致 | 实跑输出 == 12 键 | subprocess |
| V08 | 模板为活占位符模板 | 去注释后占位符集合 == K 且 > 0 | 正则扫描 |
| V09 | 模板无旧耦合 | 无旧 5 区块、无旧 38 键占位符 | 字符串检索 |
| V10 | 受控变量 | A/B 仅 `PCG_CELL_5` 不同 | JSON 差分 |
| **V11** | **主证据：改数据改变页面** | 两份 HTML 字节不同且 RC=0 | **实跑渲染** |
| **V12** | 差异定位 | B 的 CELL_5 换回 A 值后与 A 逐字相等 | 差分替换 |
| V13 | golden 逐字比对 | 重跑产物 == 入库 golden | 文件比对 |
| V14 | 残留占位符 = 0 | 去注释后 `{{...}}` 零命中 | 正则扫描 |
| V15 | HTML 转义 | `< > & " '` 全实体化、无裸 `<script>` | 输出检索 |
| V16 | 漏填告警 | 删一键后 stderr 含 `WARN` 与键名 | subprocess |
| V17 | 输出确定性 | 同 data 两次渲染字节相同 | 重复实跑 |
| V18 | 全文漂移收口 | §2.1 限定／6+1 计数／双编号 0／0.7.0／P1P2／元数据同步共 13 子项 | 全文检索 |
| V19 | 治理资产齐备 | K2 声明==实测==表行；19 项清单／sha256／lint 齐备 | 计数 + 存在性 |

> V19 对仓外旧 `render.py` 的哈希校验为**可选**：文件不可达时打印 `SKIP` 并明示，不计 FAIL、不伪装通过，保证第三方在干净环境也能 19/19。

**换行口径（跨平台可复现）**：渲染器以 `newline="\n"` 写产物，golden 与运行时产物入库时均为 LF；Windows 检出可能被 `core.autocrlf` 转为 CRLF，但断言统一用 `pathlib.read_text()`（universal newlines）读回并归一化为 `\n`，故 V13 逐字比对在 LF/CRLF 两种工作区下结果一致。lint 快照同样按文本读回比对，不按原始字节哈希。此口径是 D-D①「第三方可独立复跑」的组成部分。

## 三、可回滚副本哈希登记

| 资产 | SHA-256 | 状态 |
|---|---|---|
| `~/.workbuddy/skills/gficp-grid/render.py`（v0.1.0 机制壳） | `DA26286F1020187182AD41E907430C9B78D7EB558327B88B19B13EEF1F89904E` | **本轮未改动**，天然可回滚副本 |

- 本轮不写技能目录，不删除、不覆盖旧 `render.py` / `template.html`（对齐 `miniprogram-ui-spec.md` §1.8.4）。
- 一致性锚：`render_pc_grid.py` 在 CLI 契约、`{{KEY}}` 替换、残留扫描、漏填告警四项与上述真值源对齐；新增 `html.escape` 转义为新契约要求。

## 四、复跑命令

```powershell
cd D:\03_Softwares\Portable\fuzzy-input-grid
$env:PYTHONUTF8='1'
python tests/verify_pc_grid.py          # 期望 RESULT: 19/19 PASS, RC=0
python tests/lint_docs.py --snapshot    # 期望 RC=0 / 0 ERROR / 0 WARN
# 契约或模板变更后：
python tests/verify_pc_grid.py --update-golden
```

## 五、引用关系

- 上位：`docs/decisions/ADR-002-pc-skill-asset-placement.md`、`docs/design/pc-grid-contract.md`、`docs/design/miniprogram-ui-spec.md` §1.9。
- 同类互引：`docs/INDEX.md`（K2）、`docs/design/asset-pointer-inventory.md`、`engine/README.md`。
