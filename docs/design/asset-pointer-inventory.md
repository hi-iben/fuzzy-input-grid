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

> **结论前置**：`miniprogram-ui-spec.md` §1.8.3／§1.8.4／D6 反复提及的「仓内 **7 处指针**」**口径不可对账**——全仓实测**含 `~/.workbuddy/skills/foggy-requirement-disambiguator/` 路径字面的引用共 12 处**，另有 8 处仅提及 `foggy-requirement-disambiguator` 身份或版本（不含路径）。本台账按**全量实测**枚举，替代原「7 处」计数；口径差异不隐藏、不回改历史行，按 append-only 在此登记。

## 一、枚举方法与复跑命令

```powershell
cd D:\03_Softwares\Portable\fuzzy-input-grid
Get-ChildItem -Recurse -File -Include *.md,*.json,*.html |
  Where-Object { $_.FullName -notmatch '\\\.git\\' -and $_.FullName -notmatch '\\\.workbuddy\\' } |
  Select-String -Pattern 'skills[/\\]foggy-requirement-disambiguator'
```

- 枚举时点：2026-11-10；排除 `.git/` 与 `.workbuddy/`（后者被 `.gitignore` 忽略，属平台记忆目录，非交付资产）。
- 计数口径：**按文件:行号**计一处；同一行多次出现仍计一处。
- 结果：A 类 + B 类 + C 类 = **12 处路径字面引用**；另有 D 类 8 处身份提及。原「7 处」既不等于 12，也不等于任一子类计数，判定为**历史遗留的未定义口径**，本台账不追溯其来源。

## 二、指针清单与处置（A 类：现行真值源指针，须处置）

| # | 位置 | 处置（**D6 已裁定：路线 1 留壳换芯**） | 已落地标注（可 grep 命中） | 状态 |
|---|---|---|---|---|
| A1 | `engine/README.md` 结论前置 | 不改指，版本升 2.0 | `pc-ui/2.0`、字段真源在运行时、`pc-ui-contract.md` 为镜像 | ✅ 已同步（D1） |
| A2 | `engine/README.md` 指针表 | 不改指，版本升 2.0 | `E3 现行运行时契约 pc-ui/2.0`、字段真源 `contract.json` | ✅ 已同步（D1） |
| A3 | `README.md` Status + Asset map | 不改指，版本升 2.0 | `pc-ui/2.0`（33 键）、`pc-ui-contract.md` 规格镜像 | ✅ 已同步（D1） |
| A4 | `INSTANCE.md` E1 行 | 存量正文改现行标注 | `现行契约 pc-ui/2.0 见 docs/design/pc-ui-contract.md` | ✅ 已同步（D1） |
| A5 | `INSTANCE.md` E3 行 | 存量正文改现行标注 | `现行契约 pc-ui/2.0（D1 收口）` | ✅ 已同步（D1） |
| A6 | `docs/design/concept-model.md:47` 表后 | 存量正文不改，加订正注 | `现行口径订正 2026-11-18：pc-ui/2.0，字段真源在运行时` | ✅ 已同步（D1） |

> A 类共 **6 处，全部已标注、0 处改指**（路径未变，仅版本/真源归属随 D1 选 A 更新）。D6 裁定依据：ben 发令「硬删 Skill，新建 Skill」且执行结果为「技能名未变、原位重建」→ 事实即留壳换芯；登记于 `ADR-002` §五补充条款 A.1。**MUST NOT 改指为不存在的退壳落点**。对账明细与三消费方语义比对见 `tests/evidence-pointer-audit.md`。

复跑核对（D1 后应命中 2.0 与订正注，`pc-ui/1.0` 仅余历史档）：

```powershell
Select-String -Path engine\README.md,README.md,INSTANCE.md,docs\design\concept-model.md -Pattern 'pc-ui/2.0|pc-ui/1.0|pc-ui-contract.md'
```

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
| 须处置（现行指针） | **A 类 6 处**，D6 裁定后已全部标注（0 处改指） |
| 史实／归档／身份提及 | B5 + C1 + D 类，不改 |
| 判定 | 原「7」口径未定义、不可复跑；本文以可枚举、可复跑的全量台账替代，并在规范 §1.8.3、§1.8.4、D6 三处把「7 处指针」改指本台账 |

## 七、引用关系

- 上位：`docs/decisions/ADR-002-pc-skill-asset-placement.md` §五（D6 已裁定留壳换芯、契约换版）、`engine/README.md`（真值源指针）。
- 同类互引：`docs/INDEX.md`（K2）、`docs/design/pc-ui-contract.md`（`pc-ui/2.0` 规格镜像；字段真源在运行时 `contract.json`）、`tests/INDEX.md`（验证资产台账）、`tests/evidence-pointer-audit.md`（对账明细）。
