---
title: 重构段 A 执行记录（快照 · 复用粘贴 · 四项机制改造）
id: fuzzy-input-grid-refactor-stage-a-record
type: report
asset_class: doc
domain: asset-governance
status: active
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-17
tags: [执行记录, 段A, 自包含, fail-closed, 互斥选项]
---

# 重构段 A 执行记录（2026-11-17）

- 依据：`docs/design/refactor-plan-20261117.md` 段 A（骨架与契约）。
- 入口裁决（已冻结）：① 建源树外独立环境、装四个包、模型配假替身；② 先用仓内示例起对照，真实输入 5 条后补；③ 三条授权＋四条红线全确认；④ 交付两件 ＋ 改前旧版快照。
- 交付对象：交付形态 ① 自包含 Skill（② 小程序不在本段，未开）。

## 1. 动作清单

| # | 动作 | 结果 |
|---:|---|---|
| 1 | 改机制前旧版快照 | 落 `~/.workbuddy/skills/_archive/20261117-foggy-pre-refactor/`：7 件 ＋ `SNAPSHOT-MANIFEST.md`（逐件 SHA256），不含 `__pycache__`。抽查确认其中 `render.py` 首行为 `pc-ui/1.0 渲染器（重建版）`，即改前原样 |
| 2 | 粘贴复用模块（R1–R3、R6） | 12 件逐字复制：`schema/intentspec.schema.json`（15,531B）、`schema/examples/` 5 件、`references/intent-router/` 5 件、`references/named_solution.md`（1,521B），共 76,437B。技能目录文件数 8 → 20 |
| 3 | 摘取改写（R4、R5） | intent-router `SKILL.md` 只抽 6 条路由判据（逐条标原文行号），31,006B 全文未复制；cadrage `SKILL.md` 只抽 6 条记录纪律成 `references/cadrage-rules.yaml`，22,501B 全文未复制 |
| 4 | 第三方声明（R7） | 新建 `NOTICE`（自有／第三方许可分界）＋ `references/THIRD-PARTY.md`（12 件逐件表 ＋ 摘取件另行登记 ＋ 待补项） |
| 5 | 身份与指针订正（M4） | `contract.json` 删 `truth_source`／`derivation`／`benchmark`（后者移入 `references/design-basis.md`，不进运行时）；增 `definition_holder: "runtime"`；版本 `pc-ui/1.0` → `pc-ui/2.0` |
| 6 | 9±3 显式化（M1） | 契约增 `allowed_sizes`／`illegal_size_policy: reject`／`scope_policy: reject`；渲染器非法档位由「告警按 9 渲染」改为拒绝 |
| 7 | 单格互斥选项（M2） | 契约增 `cell_options`（分隔符、2–4 项、单选、互斥、复制语义）；渲染器把格位拆为「前缀 + 互斥组」，模板加单选中 |
| 8 | 兜底选项集（M3） | 契约增 `FALLBACK_OPTIONS` 键（32 → 33）与 `fallback_options` 段；渲染器渲染独立互斥组；正文与选项两者皆空即拒绝 |
| 9 | fail-closed（M5） | 缺版本／版本不符／非法档位／越界生成／选项数越界／兜底双空，六类一律非零退出 |
| 10 | 样例与文档同步 | 样例数据升 `pc-ui/2.0`、加兜底选项、两个格位改成选项形态；重生成 `examples/render-example.html`（19,407B）；`SKILL.md` 重写为 2.0.0；`README.md` 重写 |

## 2. 机检结果

`python verify.py`：**16/16 PASS，RC=0**。逐项：

| 断言 | 覆盖 | 结果 |
|---|---|---|
| S01–S06 | 契约版本与真源声明、33 键、五区块顺序、模板键集一致、`--schema` 逐字一致 | 全过 |
| S07–S09 | 改数据必改页面、差异只落被改位、残留占位符 0 | 全过 |
| S10–S11 | 纯文本五类危险字符全转义；白名单保留表格且拦 script；class 顺序无关 | 全过 |
| S12 | 内容形态机检负向 3/3（元描述格位、错误量化措辞、兜底骨架稿） | 全过 |
| S13 | 单格互斥：C_A3 恰 1 组、组内 3 项、初始无选中；脚本先清后选、作用域限组内；跨组不串 | 全过 |
| S14 | 兜底选项 3 项渲染正常；正文与选项双空被拒；单选项被拒 | 全过 |
| S15 | 非法档位／缺版本／旧版本／选项不足／越界生成，五类全拒 | 全过 |
| S16 | 运行时三件（contract／render／template）外部路径字面 0 命中；无派生指针 | 全过 |

## 3. 「断开设计仓仍可渲染」的实证

不靠推断，做了隔离渲染：只把 `contract.json`、`template.html`、`render.py`、样例数据四件复制到系统临时目录，
该目录内无设计仓、无 `references/`、无 `schema/`；执行渲染得 **19,407B**，与在原目录渲染字节数一致。

结论：渲染链路的全部输入是「契约 ＋ 模板 ＋ 数据」三样，且都在本目录内。渲染产物里唯一出现仓名的一处，
是样例格位 C_C1 的**正文内容**（该样例本身在叙述"目标仓≠执行对象"），不是路径指针，也不构成读取依赖。

## 4. 未闭环（明确留空，不带过）

1. **MIT 许可原文未随件**：两处来源安装目录均无 `LICENSE` 文件。intent-router 有 `license: MIT` 字段可核；cadrage 连该字段也没有，其 MIT 属推定。补齐前，第三方件的许可状态只有"声明级"证据。
2. **真实输入 5 条未到**：入口裁决第 ② 项约定"先用仓内示例、后补真实输入"。故本段的端到端结论只证明**结构正确**，不证明**实际可用**；补样本后须重跑一轮对照。
3. **段 B（九个自建模块）未开工**：`scripts/` 尚不存在，`SKILL.md` 里承诺的 B0–B9 目前是"判据已写、实现未落"。
4. **形态 ②（小程序）未开**：按规划另立 Plan，本段不碰。

## 5. 边界

- 未改动 FIG 仓内任何源码、契约、夹具；未改动小程序目录；未改动外部源树任何文件（仍为只读参考）。
- 未安装任何第三方包：本段 `render.py`／`verify.py` 均为 stdlib-only，未触发依赖安装需求。
- 未新增对外发送、未联网。
