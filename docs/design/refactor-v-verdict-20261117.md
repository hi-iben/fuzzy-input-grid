---
title: 重构 V 段终验材料与裁决表（一次性人介入）
id: fuzzy-input-grid-refactor-v-verdict
type: plan
asset_class: doc
domain: asset-governance
status: active
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-17
tags: [终验, 裁决表, E2E, 介入计量, 回滚]
---

# 重构 V 段终验材料与裁决表（2026-11-17）

## 1. 这次终验是什么、不是什么

- **是**：`docs/design/refactor-plan-20261117.md` 定义的 V 段唯一一次人工裁决。段 A–C 已全部跑完，机器侧证据已齐，剩下的是「人看一眼、说行不行」。
- **不是**：不是审批（终验与审批分开，按 `FR-17`）；不替代 §6.2 那类删除类动作审批；不批准形态 ②（小程序）开工；不构成对「实际可用」的批准（原因见第 4 节）。
- **介入计量**：入口裁决 1 次（已用）＋ 本次终验 1 次 ＝ **2 次**，符合「阻塞性介入 ≤ 2」。

## 2. 交付物清单（与入口裁决定义逐项对照）

| 入口裁决定义 | 实际交付 | 证据指针 |
|---|---|---|
| ① 自包含 Skill：`SKILL.md`、`scripts/`、`schema/`、`references/`、`contract.json`、`render.py`、`verify.py`、`examples/` | 齐备（另含 `README.md`、`NOTICE`、`tests/`；共 45 件） | 技能目录；`docs/audit/refactor-stage-a-record-20261117.md` 第 1 节 |
| ② 证据包：机检输出 ＋ 用例 ＋ 覆盖对照表 | 齐备 | `docs/audit/refactor-stage-c-evidence-20261117.md` 第 1、5、6 节 |
| **不含** 小程序 | 未碰，目录只读 | 红线第 2 条 |

## 3. 六项必然裁决（每项已备证据，结论栏留空待你填）

### 裁决 1 · 交付物是否齐、是否越出范围

**现状**：两件齐；无第三件；小程序零改动；FIG 仓内只新增审计件与索引行，未改源码、契约、夹具。

**要你判断的**：这个范围算不算「就是入口裁决定义的那两件」，还是已经多做了。

### 裁决 2 · 四项机制是否按声明落地

| 机制 | 声明 | 落地证据 | 是否成立 |
|---|---|---|---|
| 9±3 显式化 | 只认 6/9/12，非法拒渲染 | `verify` S15；D3 第 9 项（旧版 WARN / 新版 RC=2） | 成立 |
| 单格互斥选项 | 同格单选，跨格跨组不串 | `verify` S13；D3 第 7 项（0 组 → 恰为带选项格位） | 成立 |
| 兜底选项集 | 与正文至少一个非空 | `verify` S14；D3 第 8 项（0 组 → 有且 ≥2 项） | 成立 |
| 身份与指针订正 | 运行时即真源，断开设计仓仍渲染 | `verify` S16；隔离目录渲染 19,407B 与原目录一致 | 成立 |
| fail-closed（实现前提） | 六类非法输入一律非零退出 | `verify` S15 五类负向；D3 第 9 项 | 成立 |

### 裁决 3 · 四条红线是否守住

| 红线 | 现状 |
|---|---|
| 源树任何文件不得复制 | 零复制；B0–B9 按判据独立编写，仅共用「能力划分」这层信息；D3 只读其渲染产物作对照 |
| 小程序目录只读 | 零改动；`foggy／skill／contract` 命中 0，与 Skill 无共享 |
| 审计件与取证副本不动 | 未删除、未迁移；`remediation-register` 仅标 superseded |
| 复用不得扩成整仓搬运 | 仅 12 件（1 schema ＋ 5 示例 ＋ 5 参考 ＋ 1 命名解法），逐件登记在 `references/THIRD-PARTY.md` |

### 裁决 4 · 机检是否可复现

| 检查 | 结果 | 复现命令 |
|---|---|---|
| 自建模块判据 | 10/10 PASS，RC=0 | `python scripts/selftest.py` |
| 技能自检 S01–S17 | 17/17 PASS，RC=0 | `python verify.py` |
| 四层测试 | 102 passed（含 5 条真实输入对照） | `pytest tests -q` |
| FIG 文档机检 | RC=0 / 0 ERROR / 0 WARN；K2 计数 38=38=38 | `python tests/lint_docs.py --snapshot` |

### 裁决 5 · 未闭环是否如实登记

四项登记（一项已转绿、三项仍开）：真实输入已到位并跑通 5 条（覆盖限定见第 4 节）；MIT 许可原文仍未随件；D3 依赖本机旧版快照（缺则 skip）；V 段终验本身未做。

**要你判断的**：这四项是否都被如实标成「未闭环」，有没有被含糊成「已完成」。

### 裁决 6 · 是否批准另立形态 ② 的 Plan

**现状**：形态 ② 一行未动。按规划，它自带入口裁决，与本件并列，不接在本件后面当续段。

**要你判断的**：是现在批准另开，还是等真实输入验完再说。**已裁决（2026-11-17）：暂时不开**，见第 6 节。

## 4. E2E 证据：已证哪一段、未证哪一段

| 项 | 状态 | 说明 |
|---|---|---|
| 同输入结构对照 | **已证** | 仓内样例，旧版对新版九项对照，差异恰好落在声明机制（证据包第 4 节） |
| 真实输入可用性 | **已证（5 条，非穷尽）** | 5 条真实模糊需求覆盖 6／9／12 三档：新版 5/5 渲染通过，旧版 5/5 拒渲染，差异只落在带候选的格位（证据包第 4.1 节） |

当前 E2E 能证到的上限是「**结构正确 ＋ 机制自洽 ＋ 不误伤未改部分 ＋ 5 条真实需求可用**」。它证不到的是覆盖边界上的东西——超长输入（>200 字）、多语言混写、带长上下文的对话式输入都还没进样本。

### 5 条真实输入（2026-11-17 已到位，结果如下）

| 样本 | 形态 | 档位 | 原文 | 结果 |
|---|---|---|---:|---|
| R-01 | 多目标矛盾 | 9 | 71 字 | 两版结构一致，差异 1 格（选项格） |
| R-02 | 信息缺失 | 6 | 55 字 | 逐字一致（6 档） |
| R-03 | 指代不清 | 9 | 55 字 | 逐字一致 |
| R-04 | 强情绪弱方向 | 9 | 63 字 | 差异 1 格（选项格） |
| R-05 | 抽象程度高 | 12 | 44 字 | 逐字一致（12 档） |

旧版对这 5 条**原样全部拒渲染**（RC=2，理由均为「RAW_INPUT 过短」），新版全部通过。真数据还打出两个自检没抓到的缺陷（`raw_input` 长度阈值、必填判定不认档位），均已修并留痕在 `references/design-basis.md`。

## 5. 我的建议（供你裁决，不代你裁决）

**建议：批准，并按覆盖边界记一条限定。**

理由：三条机制类证据（机制、红线、机检）本就是可复现的机器判据；真实输入这一层原先缺着，现在补上了，且补出来的不是「都挺好」，而是两个真缺陷加一次旧版全拒——这类结果比全绿更能说明测试真的在测东西。修完的 102 例与 5 条真实对照都可复现，没有「我说行就行」的成分。

唯一要写进裁决的一句话是**覆盖边界**：5 条样本覆盖了「模糊的四种典型形态」，没覆盖超长输入、多语言混写、带长上下文的对话式输入。这不是缺陷，是样本规模的边界；写成限定，比假装没有更省事。

若你仍认为样本不够、要按驳回处理，也站得住——那就把样本补到 8–10 条再开一次 V 段，代价是多一次介入。

## 6. 裁决记录

| 项 | 内容 |
|---|---|
| 裁决结论 | **批准**（结构验收 ＋ 5 条真实输入对照均通过；限定见下行） |
| 条件 | 一条覆盖限定：本批准只覆盖「结构正确、机制自洽、5 条真实需求可用」；未覆盖超长输入（>200 字）、多语言混写、带长上下文的对话式输入。后续若在这些形态上出现问题，属新增证据，不推翻本条，但需补验。 |
| 形态 ② 是否同步开工 | **否**——2026-11-17 明确「暂时不开」。形态 ② 仍按规划另立入口裁决，不接在本件之后当续段。 |
| 裁决人／日期 | ben ／ 2026-11-17 |

**记录出处**：本条由 agent 依据用户 2026-11-17 的指令「第 6 节那四行」＋「形态 ② 的 Plan 暂时不开」代记，结论取第 5 节建议。用户若不同意，改本表对应一行即可覆盖，其余内容不受影响。

## 7. 撤销与回滚

- **撤销条件**（与规划一致）：红线被突破，或出现「必须复制源树代码才能继续」的情形——立即停，Plan 作废并重议。
- **回滚技能**：覆盖 `~/.workbuddy/skills/_archive/20261117-foggy-pre-refactor/`（7 件 ＋ 逐件 SHA256 清单）回原目录即可，不涉及任何外部数据。
- **回滚文档**：新增审计件可整件删除，`docs/INDEX.md` 对应行与计数一并回退；本仓非破坏性，无外部副作用。
- **不滚的东西**：段 A–C 的证据一经产出即保留（它们记录的是「当时确实跑过什么」）。

## 8. 本件不构成什么

- 不构成对「真实需求可用」的批准；
- 不构成对删除源树／删除安装物／清临时区的授权（那类动作另走审批）；
- 不构成形态 ② 的开工授权——2026-11-17 已明确「暂时不开」，形态 ② 需另立入口裁决；
- 不构成对第三方 MIT 许可缺口的补正——该项仍需从上游取许可原文落 `references/LICENSES/`。

## 附录 A · 交付物字节基线（2026-11-17 终版）

验收钉在这 45 件的具体字节上：合计 320647 字节。任一件被改，下表哈希即失配——先解释改动，再谈验收。

| 文件（相对技能目录） | 字节 | SHA256 前 12 位 |
|---|---:|---|
| `contract.json` | 8389 | `E2295C0EABC0` |
| `examples/render-example.html` | 19407 | `52E1976B06BB` |
| `examples/variables-example.json` | 10017 | `EE0204A84FD2` |
| `NOTICE` | 1092 | `6C7DF161ED6A` |
| `README.md` | 5692 | `B563A1BD5FB5` |
| `references/cadrage-rules.yaml` | 4245 | `2BEE0A211954` |
| `references/design-basis.md` | 4200 | `CBA8AFB474E0` |
| `references/intent-router/ask-protocol.md` | 9605 | `6B6252BCCB0A` |
| `references/intent-router/domains.md` | 7150 | `AAFF424F1353` |
| `references/intent-router/harness-compat.md` | 11601 | `325B7D714F10` |
| `references/intent-router/intentspec.md` | 11763 | `FC68B6CEDF16` |
| `references/intent-router/probe-surfaces.md` | 9126 | `7F9029E96124` |
| `references/named_solution.md` | 1521 | `768B00ABBD07` |
| `references/THIRD-PARTY.md` | 3220 | `4B4866CA90DA` |
| `render.py` | 12228 | `13C42CD47FAF` |
| `schema/examples/ask.yaml` | 3393 | `197E1ABB0F7D` |
| `schema/examples/halt-degraded.yaml` | 2293 | `5416F830DA65` |
| `schema/examples/halt-underspecified.yaml` | 2138 | `275CFFB7D507` |
| `schema/examples/route-support.yaml` | 3283 | `67D8C0E08168` |
| `schema/examples/route.yaml` | 3029 | `609259382C22` |
| `schema/intentspec.schema.json` | 15531 | `2BA70BD7DB4F` |
| `scripts/__init__.py` | 798 | `81DE2E0EC5FE` |
| `scripts/anaphora.py` | 5674 | `A702E3D0057C` |
| `scripts/config.py` | 1556 | `ED02681EE58E` |
| `scripts/constraints.py` | 1902 | `5AA3B74EB8D2` |
| `scripts/degrade.py` | 1945 | `F0E3BCBD21E3` |
| `scripts/evidence.py` | 1684 | `C03468D1C8C6` |
| `scripts/external_fact.py` | 2587 | `59FB90F29084` |
| `scripts/machinecheck.py` | 2640 | `BB57EE645E92` |
| `scripts/models.py` | 4032 | `08982281E2E1` |
| `scripts/quantify.py` | 2442 | `0C5D1480D039` |
| `scripts/route.py` | 2647 | `7514B5A3121D` |
| `scripts/selftest.py` | 13720 | `2F1F68BF86F2` |
| `scripts/slots.py` | 2492 | `D284A35A8A66` |
| `SKILL.md` | 19890 | `EE7D90B3EF8C` |
| `template.html` | 8443 | `C5274CAD6F60` |
| `tests/conftest.py` | 279 | `A5C235E5A846` |
| `tests/fixtures/real-inputs.example.json` | 867 | `3D459083D579` |
| `tests/fixtures/real-inputs.json` | 42245 | `612C47832B25` |
| `tests/pytest.ini` | 67 | `B4D1143D9C83` |
| `tests/test_d1_modules.py` | 17422 | `B47968589A49` |
| `tests/test_d2_pipeline.py` | 7558 | `0F73E542E98F` |
| `tests/test_d3_compare.py` | 7565 | `97982146A3DB` |
| `tests/test_d3_real_inputs.py` | 6396 | `6EEB7BC312AA` |
| `verify.py` | 16873 | `E17746FBA465` |

- 口径：__pycache__ 与 *.pyc 不计入；哈希取完整 SHA256 前 12 位，够比对、不足重建。
- 回滚载体另有清单：`~/.workbuddy/skills/_archive/20261117-foggy-pre-refactor/SNAPSHOT-MANIFEST.md`。
- 运行时只依赖 contract.json／ender.py／	emplate.html 三件；scripts/ 与 	ests/ 是开发期件。
- 	ests/fixtures/real-inputs.json 含 5 条真实需求原文，属本机验证数据，不随技能分发。
