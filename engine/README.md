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
updated_at: 2026-11-09
tags: [指针, engine, 真值源, P3]
---

# engine/ 真值源指针

> **结论前置**：本目录初始化期**不承载引擎实现**，只持指针。引擎真值源＝`~/.workbuddy/skills/gficp-grid/`（SKILL.md + template.html + render.py，v0.1.0），不在本仓。本文件使空目录入库，MUST NOT 被当作引擎实现或规格副本。

## 一、边界

- 本仓本质为 Docs-as-Code 开发项目仓（`docs/design/concept-model.md` §三 E2）；`engine/` MUST NOT 复制或内嵌引擎实现（防双真源）。
- 真值源迁仓属「阶段 2」（决策项 6，延后），MUST 另立 ADR 后方可执行。
- git 不跟踪空目录：本文件让 `engine/` 入库，README 的 `engine/` 链接在提交内可达，消除 P3 悬空指针。

## 二、指针

| 实体 | 真值源 | 本仓落点 |
|---|---|---|
| E3 Skill `gficp-grid` | `~/.workbuddy/skills/gficp-grid/` | 本文件（指针） |
| E1 GFICP 协议方法抽象 | `docs/design/gficp-abstraction-model.md` | 持指针，不复制 |
| 项目本体建模 | `docs/design/concept-model.md` §三 / §四 T5 | 持指针，不复制 |

> 单一事实源纪律：本文件只持指针，MUST NOT 复制 SKILL.md 条文；指针失效时 MUST 更新本文件，不得在第三处另立副本。
