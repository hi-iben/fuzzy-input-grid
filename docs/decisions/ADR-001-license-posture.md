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

## 决策
本仓初始化阶段**不设置 LICENSE**、**不执行任何 LICENSE=MIT 操作**。许可状态：
`package.json` 用 `UNLICENSED`（SPDX）+ `private: true`；`NOTICE` 声明版权保留；README
`## License` 段声明「未授予许可、非遗漏、未来公开」。

**约束**：ADR-002 生效前，本仓 MUST NOT 新增 `LICENSE` 文件，且 MUST NOT 将 `package.json`
的 `license` 字段改为任何开源许可标识符。公开切换 MUST 走 §3.8 runbook 并另立 ADR-002。

## 理由
1. ben 明确裁定：现阶段不设 MIT。
2. GitHub Docs：无 LICENSE 时默认版权法适用，保留全部权利 —— 私有仓合法。
3. 但目标为「后续公开推进」，故不能只留空：choosealicense 建议无许可时在显著位置加
   版权声明，避免被误认为疏忽。
4. 避免返工：许可信息集中在**单一决策源**（package.json license 字段 + NOTICE + 本 ADR +
   README 一段），不逐文件加 SPDX 头；未来切换只改这 4 处 + 补 LICENSE 文件。

## 公开切换 runbook（未来执行，非本阶段）
见初始化方案 §3.8「公开切换 runbook」：5 步、全部为增量改动，无文件批量改写。

## 影响
- 中风险决策（可撤销、无外部副作用）；已由 ben 2026-11-09 裁定，无需额外审批。
- 遵循 L4 演进治理：许可变更走新 ADR（ADR-002），CHANGELOG 与 README 同步。
