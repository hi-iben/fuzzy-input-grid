---
title: 提交前 Git 治理前序工作报告（fuzzy-input-grid · T3 后）
id: fig-precommit-governance-20261118
type: report
asset_class: doc
domain: process-governance
status: active
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-18
tags: [提交前治理, local-git-toolchain, 双闸, 资产准入, FIG-001]
---

# 提交前 Git 治理前序工作报告（2026-11-18）

## 一、结论前置

**提交前两道闸均已就绪、可支撑后续提交**：全功能闸 `--mode full` EXIT=0（三道门禁全绿、预跑凭据已写入闸账且晚于 HEAD）；钩子只读闸 `--hook` EXIT=0（预跑凭据有效／快照未陈旧／形态②回归绿）。**本轮未执行 git add／git commit**，严格遵守「前序工作」边界。

存在 **3 项待 ben 决定的缺口/选择**（见 §五），其中「新验收脚本未入门禁」与「派生路径真源缺失」会影响提交分组的机检严格度，MUST NOT 静默跳过。

## 二、技能遵循核对（local-git-toolchain v2.4.0 / 契约 v1.4.0）

| 契约要求 | 本仓实例（FIG-001） | 核对结果 |
|---|---|---|
| 钩子安装 MUST 全量强制 | `tests/hooks/pre-commit` 随仓版本化，`core.hooksPath=tests/hooks` | ✅ 已接线 |
| 薄壳／fail-loud | 钩子仅 `exec python tests/precommit_gate.py --hook`，无判定逻辑、透传退出码 | ✅ 符合 |
| 防自净成环／留痕分流 | 闸账与钩子留痕落 `.workbuddy/audit/`（`.gitignore` 排除，不入版本控制） | ✅ 符合 |
| 安装登记唯一真源 | `hook-installation-registry.jsonl` FIG-001 行 `installed=true/status=compliant/verified_at=2026-11-12` | ✅ 已登记 |
| 预跑强制（§二） | 闸账最新行 `mode=full/PASS`、`epoch=1794957530 > head_ts=1794506846` | ✅ 凭据有效 |
| 双闸序列 | full → add → hook → commit → post；本次只执行 full + hook 只读验证 | ✅ 前序完成 |
| 退出码禁管道测量 | 单独执行并记录 `GATE_EXIT=0`／`HOOK_EXIT=0` | ✅ 符合 |
| 资产准入（法层指针） | 按 FESM §八／commit-gate／process-asset-governance 归类（§四） | ⚠️ 派生真源缺失，见 §五 |
| EOL 规范化（advisory 第 10 条） | `.gitattributes` `* text=auto eol=lf`；`git ls-files --eol` 全项 `i/lf` | ✅ 无 CRLF 噪音 |

## 三、门禁实跑证据

| 门禁 | 命令 | 结果 |
|---|---|---|
| 仓内最小 lint | `python tests/lint_docs.py --snapshot` | RC=0 / 0 ERROR / 0 WARN；K2 计数 42=42=42 |
| 形态①验收 | `python tests/verify_pc_ui.py` | `R-FAIL=5(定性5) U-FAIL=0 RC=0`（R 轨历史不参与门禁） |
| 形态②模块验收 | `python tests/verify_form2_ui.py` | `F2-FAIL=0 RC=0` |
| 形态②数据路径验收 | `python tests/verify_form2_data_path.py` | `D-FAIL=0 RC=0`（D1–D11；**未纳入门禁清单，见 §五-1**） |
| 全功能闸 | `python tests/precommit_gate.py --mode full` | **EXIT=0**，闸账写入 PASS |
| 钩子只读闸 | `python tests/precommit_gate.py --hook` | **EXIT=0**，预跑凭据被识别 |

## 四、资产准入归类与建议提交分组（未执行 add）

工作树共 **43 项变更**（22 已跟踪修改 + 21 未跟踪，含本报告自身）。按资产本质分类法（FESM §八）归类：

| 组 | 性质 | 文件（摘要） | 建议 |
|---|---|---|---|
| G1 文档源 | 目标产出物（spec/report/索引） | `pc-ui-contract.md`(v2.0.0)、`ADR-002`(v1.2.0)、`form2-ui-implementation-plan.md`(v2.3.0)、`form2-module-organization.md`、`form2-runtime-architecture.md`、`form2-s5-sut-comparison.md`、`docs/audit/` 8 份、`docs/INDEX.md`、`tests/INDEX.md`、`README`/`INSTANCE`/`engine/README`/`concept-model`/`miniprogram-ui-spec`/`asset-pointer-inventory`/`human-out-of-loop-*`(3) | 源组提交 |
| G2 代码源 | 目标产出物（运行时） | `miniprogram/pages/index/{index,errors,provider,generate,data-source}.js`、`cloudfunctions/generate/{index.js,package.json}`、`tests/verify_pc_ui.py`、`tests/verify_form2_data_path.py`、`tests/precommit_gate.py`(未列本次变更) | 源组提交 |
| G3 配置源 | 目标产出物 | `.gitignore` | 源组提交 |
| G4 派生产物 | 门禁重生成、派生件 | `tests/evidence-a1-a7.md`、`tests/evidence/pc-ui-{a,b,a-variant}.html`、`tests/lint-output.snapshot.md` | **派生组单独提交**；须先定义派生路径真源（§五-2） |
| G5 过程性留痕 | PA-1，不入版本控制 | `.workbuddy/audit/**`（闸账、钩子留痕、日志快照、取证脚本）、`_archive/**` | 保持 gitignore，不入库 |

> 分组依据：`derived-separate-commit`（派生/源不得同 commit）、`atomic-commit-granularity`（单 commit 单一意图）。G1/G2/G3 同属「D1 收口 + T3 落地」这一逻辑闭环，可合并为一个源提交；G4 为派生组。

## 五、待 ben 决定的缺口与选择

| # | 事项 | 性质 | 建议 |
|---|---|---|---|
| 1 | **新验收脚本未入门禁清单**：`verify_form2_data_path.py`（D1–D11）已登记 `tests/INDEX.md` #22，但 `CONTRIBUTING.md` 门禁条款（真值源）与 FIG-001 `FULL_CHECKS` 仍只有三道；闸全绿不覆盖数据路径 | 流程真值源变更（R9） | 由你裁定是否把第四道纳入 `CONTRIBUTING.md` + `FULL_CHECKS`；纳入后须重跑 `--mode full` 刷新预跑凭据 |
| 2 | **派生路径真源缺失**：契约 §三要求「派生路径真源＝项目侧单一来源定义」，本仓 `DERIVED_PATHS`/`derived_paths` 零命中，无法机检判定派生/源同批 | 实例侧契约缺口 | 由你裁定是否在本仓新增派生路径定义并接入闸脚本；未补前 G4 分组只能人工归类、不可机检兜底 |
| 3 | **提交分组与信息**：43 项按 §四分 G1–G3（源）+ G4（派生）两组；源组拟 `feat(form2-ui): D1 契约换版收口并完成 T3 本地实现与 S5 对标`，派生组拟 `chore(evidence): 重生成 PC/形态②验收产物至不动点` | 提交前口径确认 | 依 `commit-closed-loop-efficiency` §4.6 请你确认口径后执行；本轮未 add/commit |

## 六、边界声明

- 本轮**只完成提交前治理前序工作**：读技能真源、核对实例合规、跑双闸、资产准入归类、预拟分组与信息。
- **未执行** `git add`／`git commit`／`git push`；工作树变更原样保留，无暂存内容。
- 未改 `CONTRIBUTING.md`／`FULL_CHECKS`／`hook-installation-registry.jsonl` 等真值源（R9 评估≠自动修改）。
- 未改仓外 Skill 任何文件（含 `.codebuddy/skills/local-git-toolchain`）；只读引用。
- Lint 快照与证据产物由门禁脚本重生成；闸账为追加写（审计面，不入版本控制）。

## 七、后续裁决与执行（2026-11-18，ben 授权）

> 本节为 append-only 追加；§一–§六是前序工作时点的事实留痕，不回改。

| # | §五 待决项 | 裁决 | 执行 |
|---|---|---|---|
| 1 | 新验收脚本未入门禁 | **纳入第四道** | `CONTRIBUTING.md` 门禁条款改为四道；`tests/precommit_gate.py` 的 `FULL_CHECKS` 增 `verify_form2_data_path.py`，docstring/输出同步为「四道」；重跑 `--mode full` 刷新预跑凭据 |
| 2 | 派生路径真源缺失 | **本次不引入** | 属治理机制扩展（新建真源 + 改机检逻辑），超出「D1+T3 收口」单一闭环；契约 §七「法层准入判定 ＞ 双闸序列 ＞ 实例侧纳管」——本次用显式路径分组已人工保证派生/源分离，不阻塞提交。留作后续独立 P 阶段治理项 |
| 3 | 提交分组口径 | **按建议三条分组** | G1–G3 源组 → G4 派生组 → 报告/索引组（索引刷新排最后，符合 `solution-landing-sequence`）；三条信息均过 Conventional Commits 正则预检 |

**执行纪律**：每组提交前重跑全功能闸刷新预跑凭据（HEAD 推进后旧凭据失效），显式路径 `git add`（MUST NOT `add -A`），钩子自动执行只读闸，`--post` 自检；退出码单独测量不经管道。
