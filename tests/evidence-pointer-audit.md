---
title: 指针对账与三消费方语义比对（M-02 / M-07）
id: fig-evidence-pointer-audit
type: report
asset_class: doc
domain: asset-governance
status: active
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-10
tags: [证据, 指针对账, 语义比对, D6, M-02, M-07]
---

# 指针对账与三消费方语义比对（M-02 / M-07）

> **结论前置**：D6 按事实裁定为**留壳换芯**（`foggy-requirement-disambiguator` 身份沿用、原位重建）。A 类 6 处指针**无需改指，仅标注契约已换版至 `pc-ui/1.0`**；三消费方做逐文件语义比对，结论为 **2 处兼容 / 1 处措辞差异（语义等价，需对齐）/ 0 处需改指**。不再以「装载零悬空」概括语义兼容。

## 一、A 类 6 处指针对账（M-02 完成判据：可 grep 命中）

| # | 位置 | 处置 | grep 命中锚 |
|---|---|---|---|
| A1 | `engine/README.md` | 标注换版 | `pc-ui-contract.md` / `pc-ui/1.0` / `ADR-002` 补充条款 |
| A2 | `engine/README.md` 指针表 | 标注换版 | `pc-ui/1.0` 行 |
| A3 | `README.md` Status / Asset map | 标注换版 + 换链接 | `pc-ui-contract.md` |
| A4 | `INSTANCE.md:44` | 加行末注 | `pc-ui/1.0` |
| A5 | `INSTANCE.md:46` | 加行末注 | `pc-ui/1.0` |
| A6 | `docs/design/concept-model.md:47` | 加行末注 | `pc-ui/1.0` |

核对命令：

```powershell
Select-String -Path engine\README.md,README.md,INSTANCE.md,docs\design\concept-model.md -Pattern 'pc-ui/1.0|pc-ui-contract.md'
```

> 附：CHANGELOG 与仓外 `_MANIFEST.md` 两处也同步了契约换版措辞，共 6 类 8 个文件，无互斥表述（旧 `pc-grid/1.0` 仅出现在标 `superseded` 的归档与修订记录里）。

## 二、三消费方逐文件语义比对（M-07）

比对对象 = 新 `~/.workbuddy/skills/foggy-requirement-disambiguator/SKILL.md`（v1.0.0）；比对方式 = 逐行定位 `foggy-requirement-disambiguator` 引用 + 流程关键词集合差集。

| # | 消费方 | 引用位置 | 引用语义 | 与新 SKILL.md 比对 | 定性 |
|---|---|---|---|---|---|
| C1 | `work-mgmt` | `SKILL.md:23` | 「Step 0 分流决策树：创作/开发 → `foggy-requirement-disambiguator` 发散 + 落库」 | 新 SKILL.md 有 Step 0 / 发散 / 九宫格；引用未列细粒度流程词 | **兼容**（抽象层引用，不绑定具体流程条文） |
| C2 | `work-mgmt-create-task` | `SKILL.md:26,28,32`（3 处） | 「AI 修正/结构化（5W1H 补全 · 意图离散度 · 矛盾检测 · 越权阻断）」「4D 坐标」「结构化发散引擎」 | 5W1H / 意图离散度 / 矛盾检测 / 4D **全部命中**；「越权阻断」原初差异已修复 | **已对齐**：新 SKILL.md Step 0 改为「越权阻断（越权指令安全阻断，不输出九宫格）」，原词可 grep 命中；按存量纪律未改消费方 |
| C3 | `prompt-workbench` | `references/capability-layer-map.md:27` | 「域自治层（技能自包含）／治理边界 R1／gen-index 纳入条件＝直接含 SKILL.md」 | 新目录直接含 `SKILL.md`，域自治层归属不变 | **兼容**（纯治理层登记，无流程语义） |

**差集明细**（引用有 / 新无）：初测仅 C2 的「越权阻断」1 项；已在新 SKILL.md Step 0 补回原词，复测差集为 **∅**（本轮已闭环）。
**差集明细**（新有 / 引用无）：`render.py` / `template.html` / `九宫格` / `区块 5` / `正交` / `误读风险` / `锚点` 等，属**新增实现细节**，消费方不依赖，不产生悬空。

| 项 | 结果 |
|---|---|
| 路径层悬空 | **0**（`~/.workbuddy/skills/foggy-requirement-disambiguator/` 存在且含 `SKILL.md`，3 处装载名全部可达） |
| 语义层需改指 | **0** |
| 语义层需措辞对齐 | 初测 1 项（C2「越权阻断」）→ **已对齐，剩余 0** |
| 结论 | 不再以「装载零悬空」概括语义兼容；3 个消费方逐文件比对后全部有定性：2 兼容 + 1 措辞差异已对齐，0 需改指 |

## 三、引用关系

- 上位：`docs/decisions/ADR-002-pc-skill-asset-placement.md` §五补充条款、`docs/design/asset-pointer-inventory.md`。
- 同类互引：`tests/evidence-a1-a7.md`、`tests/evidence-manifest.md`、`tests/INDEX.md`。
