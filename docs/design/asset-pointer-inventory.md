---
title: GFICP 真值源指针台账（全仓实测枚举）
id: fig-asset-pointer-inventory
type: reference
asset_class: doc
domain: asset-governance
status: active
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-10
tags: [指针台账, 真值源, ADR-002, 形态①, 全量枚举]
---

# GFICP 真值源指针台账

> **结论前置**：`miniprogram-ui-spec.md` §1.8.3／§1.8.4／D6 反复提及的「仓内 **7 处指针**」**口径不可对账**——全仓实测**含 `~/.workbuddy/skills/gficp-grid/` 路径字面的引用共 12 处**，另有 8 处仅提及 `gficp-grid` 身份或版本（不含路径）。本台账按**全量实测**枚举，替代原「7 处」计数；口径差异不隐藏、不回改历史行，按 append-only 在此登记。

## 一、枚举方法与复跑命令

```powershell
cd D:\03_Softwares\Portable\fuzzy-input-grid
Get-ChildItem -Recurse -File -Include *.md,*.json,*.html |
  Where-Object { $_.FullName -notmatch '\\\.git\\' -and $_.FullName -notmatch '\\\.workbuddy\\' } |
  Select-String -Pattern 'skills[/\\]gficp-grid'
```

- 枚举时点：2026-11-10；排除 `.git/` 与 `.workbuddy/`（后者被 `.gitignore` 忽略，属平台记忆目录，非交付资产）。
- 计数口径：**按文件:行号**计一处；同一行多次出现仍计一处。
- 结果：A 类 + B 类 + C 类 = **12 处路径字面引用**；另有 D 类 8 处身份提及。原「7 处」既不等于 12，也不等于任一子类计数，判定为**历史遗留的未定义口径**，本台账不追溯其来源。

## 二、指针清单与处置（A 类：现行真值源指针，须处置）

| # | 位置 | 当前表述要点 | 处置（D-A② / 留壳或退壳未定） | 验证 |
|---|---|---|---|---|
| A1 | `engine/README.md:18` | 结论前置：引擎真值源＝`~/.workbuddy/skills/gficp-grid/`（SKILL.md + template.html + render.py，v0.1.0） | **更新**：保持「真值源在技能目录域、本仓只持指针」，补注契约已换版为 `pc-grid/1.0`、规格真值源在 `docs/design/pc-grid-contract.md`、决策见 ADR-002、D6 待裁定 | 链接悬空 0；`V16` 断言 |
| A2 | `engine/README.md:30` | 指针表 E3 Skill `gficp-grid` → 本文件（指针） | **更新**：同一行补 ADR-002 与契约文档两个落点 | `V16` |
| A3 | `README.md:8` | Status 段：引擎真值源位于 `~/.workbuddy/skills/gficp-grid/` | **更新**：补 `pc-grid/1.0` 与 ADR-002 指针；不改指为「已迁仓」 | `V16` |
| A4 | `INSTANCE.md:44` | E1 GFICP 协议方法 → `~/.workbuddy/skills/gficp-grid/`、`docs/design/gficp-abstraction-model.md` | **标注**：补「运行时契约见 `pc-grid-contract.md`」；存量正文不改写，按 D 类迁移约定仅加行末注 | `V16` |
| A5 | `INSTANCE.md:46` | E3 Skill `gficp-grid`（不在本仓）／`engine/` 初始化期持指针 | **标注**：同上，补 ADR-002 注；「空目录未入库」为历史时点结论，已在 P3 由 `engine/README.md` 收口，不回改 | `V16` |
| A6 | `docs/design/concept-model.md:47` | E3 Skill（SKILL.md + template.html + render.py，v0.1.0），真值源在技能目录 | **标注**：加行末注指向 ADR-002；属迁移存量报告，正文不改 | `V16` |

> A 类共 **6 处**。路线 1（留壳）：全部「标注契约已换版」，无需改指。路线 2（退壳）：A1–A6 统一改指新技能落点，并同步 K2 索引与本台账。**在 D6 裁定前 MUST NOT 提前改指**（对齐 §1.8.4 执行前提）。

## 三、史实引用（B 类：记录旧版位置／版本基线，不改）

| # | 位置 | 性质 | 处置 |
|---|---|---|---|
| B1 | `miniprogram-ui-spec.md:20` | 实体边界：平台 Skill 非当前项目、准备弃用 | 史实，不改；D-C② 后由 §1.9 统一口径覆盖 |
| B2 | `miniprogram-ui-spec.md:32` | 版本基线表：旧版 SKILL.md v0.1.0 | 史实，不改 |
| B3 | `miniprogram-ui-spec.md:83` | §1.5 实体边界结论 | 史实，不改 |
| B4 | `miniprogram-ui-spec.md:98` | 硬编码判定：template.html 11,348 B / 37 活占位符实测 | 史实，不改 |
| B5 | `miniprogram-ui-spec.md:123` | §1.6 迁移核验：4 件模板体系资产不在本仓 | 史实，不改 |

> B 类共 **5 处**：它们描述的是「旧版资产在哪」这一可核事实，不随新版落点变更；若误改为新落点会**销毁取证能力**。

## 四、归档存量（C 类：豁免）

| # | 位置 | 性质 | 处置 |
|---|---|---|---|
| C1 | `_archive/20260630-engine-history/_manifest.md:8` | 归档判定依据：「现行真值源已迁至 `~/.workbuddy/skills/gficp-grid/SKILL.md`」 | **不改**：归档件为历史时点快照，按 D 类迁移约定「正文零改动」，仅在本台账登记其存在 |

## 五、身份提及（D 类：不含路径，不指向真值源，本轮不改）

`CHANGELOG.md:29`（对齐 v0.1.0）、`README.md:12`（CLI `gficp render` 预留名）、`INSTANCE.md:18`（实例化边界）、`docs/INDEX.md:52`（链接校验记录）、`docs/P0-CLOSEOUT-EVIDENCE.md:150`、`_archive/20260630-engine-history/_manifest.md:8`（同 C1，按内容重复计入）、`docs/research/context-analysis-2026-08-26.md` 多处（历史叙事）、`docs/research/gficp-search-benchmark.md:6/136/143`（检索报告边界声明）。

> D 类为版本／身份／历史叙事提及，**不构成真值源指针**，不随落点变更；列于此仅为证明「全量枚举」未遗漏，避免范围窄化。

## 六、口径结论

| 项 | 值 |
|---|---|
| 原文档声称 | 「仓内 7 处指针」（`miniprogram-ui-spec.md` :194 / :201 / :542） |
| 实测路径字面引用 | **12**（A6 + B5 + C1） |
| 须处置（现行指针） | **A 类 6 处** |
| 史实／归档／身份提及 | B5 + C1 + D 类，不改 |
| 判定 | 原「7」口径未定义、不可复跑；本文以可枚举、可复跑的全量台账替代，并在规范 §1.8.3、§1.8.4、D6 三处把「7 处指针」改指本台账 |

## 七、引用关系

- 上位：`docs/decisions/ADR-002-pc-skill-asset-placement.md`（D-A②、D6 残余）、`engine/README.md`（真值源指针）。
- 同类互引：`docs/INDEX.md`（K2）、`docs/design/pc-grid-contract.md`（规格真值源）、`tests/INDEX.md`（验证资产台账）。
