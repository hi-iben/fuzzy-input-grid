---
title: engine/ 真值源指针
id: fig-engine-pointer
type: reference
asset_class: doc
domain: asset-governance
status: active
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-10
tags: [指针, engine, 真值源, P3, ADR-002]
---

# engine/ 真值源指针

> **结论前置**：本目录**不承载引擎实现**，只持指针。形态① 四层运行时资产的真值源位于**技能目录域**（当前旧版 `~/.workbuddy/skills/gficp-grid/`，SKILL.md + template.html + render.py，v0.1.0；新版具体落点待 D6 裁定），不在本仓。运行时契约已换版为 `pc-grid/1.0`，其**规格真值源**在仓内 `docs/design/pc-grid-contract.md`；落点决策见 `docs/decisions/ADR-002-pc-skill-asset-placement.md`。本文件使空目录入库，MUST NOT 被当作引擎实现或规格副本。

## 一、边界

- 本仓本质为 Docs-as-Code 开发项目仓（`docs/design/concept-model.md` §三 E2）；`engine/` MUST NOT 复制或内嵌引擎实现（防双真源）。**ADR-002 选 D-A②（技能目录），本条约束保持不动**。
- 真值源迁仓属「阶段 2」（决策项 6，延后），MUST 另立 ADR 后方可执行；本轮未触发迁仓，决策项 6 仍开放。
- `tests/fixtures/pc-grid/` 内的机制壳是依 `pc-grid/1.0` **独立实现的最小等价测试夹具**（派生物，不进运行时链路），不是 `render.py` 的源码复制；其一致性由 `tests/verify_pc_grid.py` 断言锚定，故不构成双真源。
- git 不跟踪空目录：本文件让 `engine/` 入库，README 的 `engine/` 链接在提交内可达，消除 P3 悬空指针。

## 二、指针

| 实体 | 真值源 | 本仓落点 |
|---|---|---|
| E3 Skill `gficp-grid`（v0.1.0 旧版） | `~/.workbuddy/skills/gficp-grid/` | 本文件（指针）；新版落点待 D6，见 ADR-002 |
| E3 新版运行时契约 `pc-grid/1.0` | 技能目录域（D6 裁定后登记） | **`docs/design/pc-grid-contract.md`（规格唯一权威源）** |
| E3 形态① 落点决策 | `docs/decisions/ADR-002-pc-skill-asset-placement.md` | 仓内持有（决策档） |
| E3 可复现验证夹具 | 仓内 `tests/`（派生物） | `tests/INDEX.md`（台账） |
| E3 全仓指针清单 | `docs/design/asset-pointer-inventory.md` | 仓内持有（A 类 6 处须处置） |
| E1 GFICP 协议方法抽象 | `docs/design/gficp-abstraction-model.md` | 持指针，不复制 |
| 项目本体建模 | `docs/design/concept-model.md` §三 / §四 T5 | 持指针，不复制 |

> 单一事实源纪律：本文件只持指针，MUST NOT 复制 SKILL.md 条文；指针失效时 MUST 更新本文件，不得在第三处另立副本。**D6 裁定前 MUST NOT 提前把 A 类 6 处指针改成悬空目标**；裁定后按 `asset-pointer-inventory.md` 执行「换版标注」（留壳）或「统一改指」（退壳），并同步 K2 索引与链接校验。

## 三、引用关系

- 上位：`docs/decisions/ADR-002-pc-skill-asset-placement.md`。
- 同类互引：`docs/design/asset-pointer-inventory.md`、`docs/design/pc-grid-contract.md`、`tests/INDEX.md`、`docs/INDEX.md`（K2）。
