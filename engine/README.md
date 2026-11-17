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

> **结论前置**：本目录**不承载引擎实现**，只持指针。形态① 运行时资产位于**技能目录域** `~/.workbuddy/skills/foggy-requirement-disambiguator/`（D6 留壳换芯：身份沿用、原位重建；旧版 v0.1.0 已全量归档），不在本仓。现行运行时契约为 **`pc-ui/2.0`**，**字段唯一真源在运行时 `contract.json`**（`definition_holder: runtime`）；仓内 `docs/design/pc-ui-contract.md` 为规格镜像/决策记录（D1 选 A 收口 2026-11-18）；`pc-ui/1.0` 与 `pc-grid/1.0` 已标 `superseded` 并归档。落点与换版决策见 `docs/decisions/ADR-002-pc-skill-asset-placement.md` §五补充条款。本文件使空目录入库，MUST NOT 被当作引擎实现或规格副本。

## 一、边界

- 本仓本质为 Docs-as-Code 开发项目仓（`docs/design/concept-model.md` §三 E2）；`engine/` MUST NOT 复制或内嵌引擎实现（防双真源）。**ADR-002 选 D-A②（技能目录），本条约束保持不动**。
- 真值源迁仓属「阶段 2」（决策项 6，延后），MUST 另立 ADR 后方可执行；本轮未触发迁仓，决策项 6 仍开放。
- 本仓不承载运行时实现；`pc-grid/1.0` 的测试夹具与 19 项断言已归档 `_archive/20261110-pc-grid-v070/`。现行验收 `tests/verify_pc_ui.py` 直接对技能目录 `pc-ui/2.0` 资产实跑（2.0 轨为门禁、旧轨仅历史），不构成双真源。
- git 不跟踪空目录：本文件让 `engine/` 入库，README 的 `engine/` 链接在提交内可达，消除 P3 悬空指针。

## 二、指针

| 实体 | 真值源 | 本仓落点 |
|---|---|---|
| E3 Skill `foggy-requirement-disambiguator`（v1.0.0 重建） | `~/.workbuddy/skills/foggy-requirement-disambiguator/` | 本文件（指针）；D6 留壳换芯已裁定，见 ADR-002 §五 |
| E3 现行运行时契约 `pc-ui/2.0` | 技能目录域 `foggy-requirement-disambiguator/contract.json`（**字段真源**） | `docs/design/pc-ui-contract.md`（规格镜像/决策记录，非第二字段表） |
| E3 形态① 落点决策 | `docs/decisions/ADR-002-pc-skill-asset-placement.md` | 仓内持有（决策档） |
| E3 可复现验证夹具 | 仓内 `tests/`（派生物） | `tests/INDEX.md`（台账） |
| E3 全仓指针清单 | `docs/design/asset-pointer-inventory.md` | 仓内持有（A 类 6 处须处置） |
| E1 GFICP 协议方法抽象 | `docs/design/gficp-abstraction-model.md` | 持指针，不复制 |
| 项目本体建模 | `docs/design/concept-model.md` §三 / §四 T5 | 持指针，不复制 |

> 单一事实源纪律：本文件只持指针，MUST NOT 复制 SKILL.md 条文；指针失效时 MUST 更新本文件，不得在第三处另立副本。**D6 裁定前 MUST NOT 提前把 A 类 6 处指针改成悬空目标**；裁定后按 `asset-pointer-inventory.md` 执行「换版标注」（留壳）或「统一改指」（退壳），并同步 K2 索引与链接校验。

## 三、引用关系

- 上位：`docs/decisions/ADR-002-pc-skill-asset-placement.md`。
- 同类互引：`docs/design/asset-pointer-inventory.md`、`docs/design/pc-ui-contract.md`（`pc-ui/2.0` 规格镜像；字段真源在运行时）、`tests/INDEX.md`、`docs/INDEX.md`（K2）。
