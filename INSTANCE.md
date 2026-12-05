---
title: fuzzy-input-grid 实例化蓝图（INSTANCE）
id: fuzzy-input-grid-instance
type: spec
asset_class: doc
domain: asset-governance
status: draft
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-09
tags: [实例化, PFA, 实例边界, 真值源, fuzzy-input-grid]
---

# fuzzy-input-grid 实例化蓝图

> **结论前置**：本仓是 GFICP 协议（{{GFICP_FULL_NAME_TBD}}）的 **Docs-as-Code 开发项目仓**，不是协议本体；Skill `foggy-requirement-disambiguator` 与微信小程序是协议的两个**具体实例**，「交付载体」是二者在交付关系中的**角色**，非本质属性。本文件只声明实例边界、真值源落点与待裁定项；概念判据一律持指针，不复制条文（防双真源）。

## 一、项目身份

| 项 | 值 | 真值源 |
|---|---|---|
| 仓名 / 根路径 | `fuzzy-input-grid` / `D:/03_Softwares/Portable/fuzzy-input-grid` | `git rev-parse --show-toplevel` |
| 本质属性 | Docs-as-Code 开发项目仓（承载协议规格 + 实例化过程 + 实例产物） | `docs/design/concept-model.md` §三 E2 |
| 当前阶段 | P0 已建仓并提交 `7fffd02`；P2 / P3 未启动 | `git log`、根 `README.md` §Status |
| 许可姿态 | `UNLICENSED` + `private: true`，无 `LICENSE` 文件 | `docs/decisions/ADR-001-license-posture.md`（唯一决策源） |
| 全称 | `{{GFICP_FULL_NAME_TBD}}` 占位，待 ben 裁定 | 根 `README.md` 第 3–4 行、`CHANGELOG.md` |
| 协作边界 | 远程单仓，`origin` 指向 GitHub（2026-12-06 由私有转 public 以启用分支保护）；push 仍属人工闸须与 commit 分离 | `git remote -v`；`CONTRIBUTING.md` §纪律 |

**约束**：全称钉死后 MUST 同步替换 README 与 CHANGELOG 中的占位符（单一事实源）；MUST NOT 在第三处另立全称副本。

## 二、实例边界（指针，不复制）

- 三元组（实体, 角色, 关系）与边界条件 → `docs/design/concept-model.md` §四 T1–T6。
- 实例化声明 A（协议 → Skill）/ B（协议 → 小程序）→ 同文件 §五；A/B 是本文件「实例边界」节的输入，此处不重述。
- 层检查（层随关系变，不得写为实体属性）→ 同文件 §六。
- 上位规范 → `~/.workbuddy/rules/global/多层次混合实例化场景的概念建模规范.mdc`（持指针）。

## 三、真值源落点

| 实体 | 真值源 | 本仓落点 |
|---|---|---|
| E1 GFICP 协议方法 | `~/.workbuddy/skills/foggy-requirement-disambiguator/contract.json`（字段真源）、`docs/design/gficp-abstraction-model.md` | 规格文档（镜像/指针）；现行契约 `pc-ui/2.0` 见 `docs/design/pc-ui-contract.md`（D1 选 A 收口 2026-11-18） |
| E2 本仓 | 本文件 + 根 `README.md` | 仓根 |
| E3 Skill `foggy-requirement-disambiguator` | `~/.workbuddy/skills/foggy-requirement-disambiguator/`（不在本仓） | `engine/` 初始化期持指针；D6 留壳换芯已裁定、现行契约 `pc-ui/2.0`（D1 收口），见 ADR-002 §五 |
| E4 微信小程序 | **已裁定：仓内交付物**（决策项 7，2026-11-12 ben 发令） | `docs/compliance/`（P2 待补四件套）；形态②规格与 plan 已同仓；**S2 工程目录已落定＝仓根 `miniprogram/`**（自包含小程序工程，与 `docs/`/`tests/`/`engine/` 并列，不新建顶层域） |
| 决策记录 | `docs/decisions/ADR-001-license-posture.md` | 同左 |

## 四、待裁定项（显式声明歧义，禁止默认）

1. GFICP 全称 → 占位符，ben 裁定后替换（决策项 2）。
2. E4 小程序归属：**已裁定＝仓内交付物**（PFA 实例化 #3 / 决策项 7，2026-11-12 ben 发令；理由＝与 `gfig-ui/2.0` 契约同仓、引用路径短、无需跨仓指针）。**具体工程目录已随 S2 落定＝`miniprogram/`**（2026-11-12），按仓库现有分层择定，MUST NOT 再改指其他目录。
3. 引擎真值源迁仓（阶段 2）→ 须另立 ADR，不在本阶段。
4. 源清理与公开切换 → 见 `docs/decisions/ADR-001-license-posture.md` §公开切换 runbook（5 步已内联进该 ADR，G1 按 B 收口）。初始化方案真实落点＝WorkBuddy 会话目录 `C:/Users/ben/WorkBuddy/20260328024359/docs/gficp-repo-init-plan-2026-11-07.md`，属仓外历史规划件，仓内不引用；对账结论见 `docs/P0-CLOSEOUT-EVIDENCE.md` §2.3。

## 五、状态说明（G2 口径 · 2026-11-09 采纳）

**P0 已完成**（`7fffd02`；§3.5 步骤 0–5 全部执行且提交）。闭口度＝**条件闭口（里程碑 1.1）**：3 份补充资产待纳入版本、2 处 §3.8 引用待改指仓内 ADR-001，二者收口后转完全闭口。

- 该口径只描述整体闭口度，**不否定「P0 已完成」这一事实**。
- G1 按 B 收口：45 KB 方案文档不迁入本仓；README 与 ADR-001 的 §3.8 引用改指本仓 ADR-001，5 步 runbook 内联进该 ADR（许可决策单一事实源）。引用点实测 3 处（README 1 处、ADR-001 2 处），口径中「2 处」按文件计。
- 本轮提交后上述两项收口条件均已满足，闭口度转**完全闭口**；此处保留里程碑 1.1 定义以存演进轨迹。
- 本文件由 P0 复核序列补齐（方案 §3.2 列 MUST、§3.5 命令序列漏写）；方案 §3.5 已补 3b 持指针注记，MUST NOT 复制全文。
