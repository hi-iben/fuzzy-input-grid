---
title: pc-grid/1.0 历史资产归档说明
id: fig-archive-pc-grid-v070
type: reference
asset_class: doc
domain: asset-governance
status: superseded
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-10
tags: [归档, superseded, pc-grid, 被取代]
---

# `pc-grid/1.0` 历史资产归档（superseded）

> **结论前置**：本目录资产来自 `549243d`（v0.7.0），其契约 `pc-grid/1.0`（12 键 `PCG_*` / 纯文本 / 禁 5 区块）已由 **`pc-ui/1.0`**（`docs/design/pc-ui-contract.md`）**取代**。按 M-01「消除双真源、恢复单向派生」，从活跃目录移入本归档；**不参与运行时链路、不作为现行验收依据、不得据此判定新 Skill**。

## 一、归档清单

| # | 原路径 | 归档路径 | 字节 | 状态 |
|---|---|---|---|---|
| 1 | `docs/design/pc-grid-contract.md` | `_archive/20261110-pc-grid-v070/pc-grid-contract.md` | 7496 | superseded |
| 2 | `tests/verify_pc_grid.py` | 同目录 `verify_pc_grid.py` | 14238 | superseded（原 19 项断言） |
| 3 | `tests/fixtures/pc-grid/`（8 件） | 同目录 `fixtures-pc-grid/` | — | superseded（含 `_out/` 生成物 5 件） |

`fixtures-pc-grid/` 明细：`data-a.json`(2016)、`data-b.json`(2068)、`golden-a.html`(2807)、`golden-b.html`(2891)、`render_pc_grid.py`(4469)、`template.html`(1294)、`_out/` 5 件。

## 二、取代原因

- 用户裁定「之前所有输入、设置都是**待订正对象，不是依据**」「以当前仓 PC 端 UI 视图为基准逆向提炼」；`pc-grid/1.0` 是上一轮自建的最小测试夹具契约（12 个 `PCG_CELL_n`），并非从 6 份 PC HTML 逆向得出。
- `pc-ui/1.0` 从 6 份 HTML + `vars.json` 逆向出 38 键、五区块、9/12 显隐与 `GUIDE_TABLE` 富文本，与基准一致。
- 两套 `schema_version` 并存会造成双真源；本归档后全仓唯一现行 `schema_version = pc-ui/1.0`。

## 三、现行验收

- 规格真值源：`docs/design/pc-ui-contract.md`。
- 验收脚本：`tests/verify_pc_ui.py`（A1–A7 双轨明细）；证据：`tests/evidence-a1-a7.md`。
- 平台 Skill 自检：`~/.workbuddy/skills/gficp-grid/verify.py`（12 项，仅作 Skill 内部自检，不代判仓内 A1–A7）。

## 四、回滚

```powershell
cd D:\03_Softwares\Portable\fuzzy-input-grid
# 仅在 ben 明确发令「回退到 pc-grid/1.0」时执行；执行前须先归档当前 pc-ui 资产
Move-Item _archive\20261110-pc-grid-v070\pc-grid-contract.md docs\design\pc-grid-contract.md
Move-Item _archive\20261110-pc-grid-v070\verify_pc_grid.py tests\verify_pc_grid.py
Move-Item _archive\20261110-pc-grid-v070\fixtures-pc-grid tests\fixtures\pc-grid
```

> MUST NOT 直接覆盖现有文件；回退前必须把当前 `pc-ui/1.0` 资产另行归档，且同步回滚 §1.9、A1–A7、ADR-002 补充条款、CHANGELOG、K2 索引。
