---
title: ADR-001 许可姿态：暂不授予开源许可，按公开预备预留
id: ADR-001-license-posture
type: decision
domain: asset-governance
status: accepted
level: v1.0
language: zh-CN
owner: ben
tags: [许可, 公开预备, ADR, LICENSE, SPDX]
updated_at: 2026-11-09
---

# ADR-001 许可姿态（License Posture）

> **结论前置**：本仓当前不授予任何开源许可（`UNLICENSED` + `private: true`，无 `LICENSE` 文件）；ADR-002 生效前 MUST NOT 新增 `LICENSE` 或改 `license` 字段。公开切换流程以本 ADR §公开切换 runbook 为**仓内唯一权威源**。

## 决策
本仓初始化阶段**不设置 LICENSE**、**不执行任何 LICENSE=MIT 操作**。许可状态：
`package.json` 用 `UNLICENSED`（SPDX）+ `private: true`；`NOTICE` 声明版权保留；README
`## License` 段声明「未授予许可、非遗漏、未来公开」。

**约束**：ADR-002 生效前，本仓 MUST NOT 新增 `LICENSE` 文件，且 MUST NOT 将 `package.json`
的 `license` 字段改为任何开源许可标识符。公开切换 MUST 走本 ADR §公开切换 runbook 并另立 ADR-002。

## 理由
1. ben 明确裁定：现阶段不设 MIT。
2. GitHub Docs：无 LICENSE 时默认版权法适用，保留全部权利 —— 私有仓合法。
3. 但目标为「后续公开推进」，故不能只留空：choosealicense 建议无许可时在显著位置加
   版权声明，避免被误认为疏忽。
4. 避免返工：许可信息集中在**单一决策源**（package.json license 字段 + NOTICE + 本 ADR +
   README 一段），不逐文件加 SPDX 头；未来切换只改这 4 处 + 补 LICENSE 文件。

## 公开切换 runbook（未来执行，非本阶段）

> **权威源声明**：本节是**仓内唯一**公开切换流程定义，自初始化方案迁入后由本 ADR 持有；README 与本 ADR 其他段落 MUST 指向本节，MUST NOT 再指向仓外方案文档。方案文档为 WorkBuddy 会话目录中的历史规划件（`C:/Users/ben/WorkBuddy/20260328024359/docs/gficp-repo-init-plan-2026-11-07.md`），不进本仓、不作运行时依赖。

```
1. 新增根目录 LICENSE（选定许可全文，SPDX 标识符命名/内容一致）
2. package.json: "license": "UNLICENSED" → "MIT"; 删除 "private": true
3. README.md ## License 段: 现状声明 → "MIT，见 LICENSE"
4. CHANGELOG.md: [Unreleased] 的 "License: deferred" → "License: MIT"
5. docs/decisions/ADR-002-license-open.md（L4 演进治理）；可选：
   逐文件 SPDX 头 + LICENSES/ + .reuse/dep5（E4，若追求 REUSE 合规再上）
```

**无需改动**：`NOTICE`（版权主体不变）、`.gitignore`、目录结构、15 个迁移资产、`engine/` 指针关系、concept-model/compliance 文档内容 → 即「无需大规模返工」的可核验定义。

**口径与约束**：
- 上列 `MIT` 为迁入时的**示例值**，实际以 ADR-002 裁定的**选定许可**为准；本仓不写死 MIT。
- 第 1、2 步在本 ADR 约束期内（ADR-002 生效前）MUST NOT 执行；公开切换 MUST 另立 ADR-002。
- 改仓库可见性、对外发布属外部副作用，须 ben 显式发令；2026-12-06 ben 发令将仓库转 GitHub public（目的：启用 `main` 分支保护），`origin` 指向 GitHub，**公开可见不等于授予许可**，本 ADR 许可决策不变。此前「无远程、不接远程、不 push」为 2026-11-09 裁定时的历史事实，已随该发令订正；push 仍属人工闸须与 commit 分离。

## 影响
- 中风险决策（可撤销、无外部副作用）；已由 ben 2026-11-09 裁定，无需额外审批。
- 遵循 L4 演进治理：许可变更走新 ADR（ADR-002），CHANGELOG 与 README 同步。
