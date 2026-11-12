---
title: tests/ 验证与证据资产台账（v0.8.0）
id: fig-tests-index
type: reference
asset_class: doc
domain: asset-governance
status: active
level: v1.0
version: 2.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-10
tags: [验证资产, A1-A7, 证据锚, 单向派生, 口径声明]
---

# tests/ 验证与证据资产台账

> **结论前置（v0.8.0 重写）**：本台账登记 `tests/` 下全部验证与证据资产，与 `docs/INDEX.md`（K2，只索引 `docs/` 下 `.md`）**边界互斥**。现行验收＝`tests/verify_pc_ui.py`（A1–A7 双轨）；`pc-grid/1.0` 的 12 键切片资产与 19 项断言已整体归档 `_archive/20261110-pc-grid-v070/`（标 `superseded`），**不在本台账现行范围**。契约唯一真值源＝`docs/design/pc-ui-contract.md`（`pc-ui/1.0`）。

## 一、现行资产台账

| # | 路径 | 用途 | 性质 |
|---|---|---|---|
| 1 | `tests/INDEX.md` | 本台账 | 治理 |
| 2 | `tests/verify_pc_ui.py` | **仓内独立 A1–A7 验收**（轨道 R 原判据如实报 FAIL + 定性；轨道 U 现行判据） | 可执行 |
| 3 | `tests/evidence-a1-a7.md` | A1–A7 双轨明细（由 #2 生成，勿手改） | 证据 |
| 4 | `tests/lint_docs.py` | 仓内最小 lint（L01–L08，含存量豁免清单） | 可执行 |
| 5 | `tests/lint-output.snapshot.md` | lint 输出快照（确定性，第三方逐字比对） | 证据 |
| 6 | `tests/platform-lint-output.txt` | **平台** `doc-md-governance/scripts/lint.py` 全仓 37 份 md 输出（0 ERROR / 18 WARN） | 证据 |
| 7 | `tests/evidence-pointer-audit.md` | A 类 6 处指针对账 + 三消费方语义比对 | 证据 |
| 8 | `tests/evidence-manifest.md` | M-08 数字→命令→输出锚清单 + 口径声明 | 证据 |
| 9 | `tests/evidence/pc-ui-a.html` | U4 产物锚 A（9963 B） | 证据 |
| 10 | `tests/evidence/pc-ui-b.html` | U4 产物锚 B（9885 B） | 证据 |
| 11 | `tests/evidence/s10-original-failure.txt` | S10 原始失败输出与修正 diff（P-08 补证） | 证据 |
| 12–17 | `tests/fixtures/gficp-*.html`（6 份） | 硬编码 HTML 成品页＝**结构逆向来源 / 规划与实现参考**；不进运行时链路 | 存量 |
| 18 | `tests/fixtures/gficp-dashiju-vars.json` | 30 键变量数据模型（契约 32 键的实例值来源） | 存量 |
| 19 | `tests/verify_form2_ui.py` | **形态②独立验收**（`gfig-ui/2.0`；Node 驱动真实 JS 模块验证 REQ-01～REQ-10 可机检项＋静态契约隔离审查）；MUST NOT 用形态① `verify_pc_ui.py` 代判 | 可执行 |
| 20 | `tests/precommit_gate.py` | **提交前硬闸 FIG-001**（`local-git-toolchain` 契约绑定实例）：`--mode full`／`--hook` 只读／`--post` 自检三形态 | 可执行 |
| 21 | `tests/hooks/pre-commit` | **pre-commit 薄壳钩子**（随仓版本化，`core.hooksPath=tests/hooks`；只透传闸脚本退出码） | 可执行 |

> fixtures 计数口径：**6 份 HTML + 1 份 JSON = 7 个文件**。

## 二、A1–A7 ＋ M-09 验收清单（现行；原判据结果见 `evidence-a1-a7.md` 轨道 R）

| ID | 判据（`pc-ui/1.0`） | 期望 | 取证 |
|---|---|---|---|
| A1 | 唯一 `schema_version=pc-ui/1.0`；32 键；`contract.json` 单向派生自规格 | PASS | U1 |
| A2 | 模板 32 活占位符 == 契约键集合，无成品内容，五区块按基准顺序 | PASS | U2 / U5 |
| A3 | `--schema` 与契约逐键一致；显隐改由 CSS class 驱动（模板与渲染器无 `COL_4_VISIBLE`） | PASS | U3 |
| A4 | 同一模板换数据 → 输出改变，差异仅落被改占位符位 | PASS | U4 + 产物锚 |
| A4′ | 同一数据换模板 → 输出改变 | PASS | U11 + 变体模板 `tests/templates/pc-ui-variant.html`；产物锚 `tests/evidence/pc-ui-a-variant.html` |
| A5 | 流程指向新契约；三消费方语义比对完成 | PASS | U5 + `evidence-pointer-audit.md` |
| A6 | 6 份 HTML 不进运行时链路 | PASS | U6 |
| A7 | 纯文本全转义 + 白名单危险标签拦截 + 残留 0 + 确定性 | PASS | U7 |
| **A8（M-09）** | **3 列 × N 行（6/9/12 格）、size↔行数映射、主位＝列 2 全列、备位＝列 1+3、第 4 列无残留、轴向定向 R1–R3、生成范围＝只生成可见行** | PASS | U8 |
| **A10** | **无悬空占位符：`sections` 每段占位符 ⊆ 顶层键集合，且顶层键均被 sections 或元信息覆盖** | PASS | U10 |
| **A11（A4′）** | **同数据换模板 → 输出随之改变** | PASS | U11 |
| **A12（形态机检）** | 运行时渲染器按 `content_form` 前置校验：格位成品文本／兜底分节正文／诊断量化措辞与依据标记／风险分行／输入忠实，违反 `RC=2` | PASS | 技能 `verify.py` S12 负向 2/2 被拒 ＋ 仓内 U4/U7 负例已合规 |
| **A9（分层）** | **运行时 Skill 只留身份/触发/流程/结构/机制/契约指针/引用，不含设计时考证（M-04/M-09 订正、基准选取理由、公理推导、字数统计、版本演进）** | PASS | U9 |

> **轨道 R（原 v0.7.0 判据）**：A1/A2/A3/A5/A7 共 **5 项 FAIL，全部定性「判据需修订」**；A2/A3/A5 **未标已完成**。原 19 项断言（V01–V19）已归档，不再作为现行验收依据。

## 三、口径声明（M-08）

| 口径 | 结果 |
|---|---|
| 仓内 `tests/lint_docs.py` | RC=0 / **0 ERROR / 0 WARN**（含 14 份存量显式豁免） |
| 平台 `doc-md-governance/scripts/lint.py` | RC=0 / **0 ERROR / 18 WARN**（**37 份 md**；M-08 执行前基线 31 份） |
| Skill 内部 `verify.py` | 12/12 PASS，**仅作自检，不代判仓内 A1–A7** |
| 仓内验收（形态①） | `verify_pc_ui.py`：R-FAIL=5（定性 5）、U-FAIL=0、RC=0 |
| 仓内验收（形态②） | `verify_form2_ui.py`：F2-FAIL=0、RC=0（REQ-01～REQ-10 可机检项；设备侧 4 项属 S3 待验，MUST NOT 冒充全量通过） |
| 提交前硬闸（FIG-001） | `precommit_gate.py --mode full`（add 前预跑）→ `--hook`（钩子只读）→ `--post`（提交后自检）；负向实证 2026-11-12 通过 |

三者口径不同，MUST NOT 混称「全仓 0 WARN」；形态①／形态② 契约不同，MUST NOT 互相代判；闸三形态不替代三道门禁。

## 四、复跑命令

```powershell
cd D:\03_Softwares\Portable\fuzzy-input-grid
$env:PYTHONUTF8='1'
python tests/verify_pc_ui.py          # 形态① A1-A7 双轨；期望 R定性5 / U 11/11 / RC=0
python tests/verify_form2_ui.py       # 形态② REQ 可机检；期望 F2-FAIL=0 / RC=0
python tests/lint_docs.py --snapshot  # 仓内 lint；期望 0 ERROR / 0 WARN
python tests/precommit_gate.py --mode full  # FIG-001：add 前 MUST 跑，写预跑凭据
python tests/precommit_gate.py --post       # 提交后自检：Conventional + 暂存清空
$md = (Get-ChildItem -Recurse -File -Filter *.md | ? FullName -notmatch '\\.git\\|\\.workbuddy\\').FullName
python C:\Users\ben\.workbuddy\skills\doc-md-governance\scripts\lint.py --profile auto $md
```

## 五、引用关系

- 上位：`docs/design/pc-ui-contract.md`、`docs/decisions/ADR-002-pc-skill-asset-placement.md` §五。
- 已取代：`_archive/20261110-pc-grid-v070/`（12 键切片、golden、19 项断言）。
- 同类互引：`docs/INDEX.md`（K2）、`docs/design/asset-pointer-inventory.md`、`engine/README.md`。
