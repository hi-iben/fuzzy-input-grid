---
title: tests/ 验证与证据资产台账（T3 数据路径验收增补）
id: fig-tests-index
type: reference
asset_class: doc
domain: asset-governance
status: active
level: v1.0
version: 4.1.0
language: zh-CN
owner: ben
updated_at: 2026-11-20
tags: [验证资产, A1-A7, 证据锚, 单向派生, 口径声明]
---

# tests/ 验证与证据资产台账

> **结论前置（v1.1.0，E2E 增补）**：本台账登记 `tests/` 下全部验证与证据资产，与 `docs/INDEX.md`（K2，只索引 `docs/` 下 `.md`）**边界互斥**。形态① 现行门禁＝`tests/verify_pc_ui.py` U 轨（`pc-ui/2.0`，U1–U14，RC=0），R 轨仅历史；`pc-grid/1.0`、`pc-ui/1.0` 均 `superseded`。形态② 八套独立验收：**`verify_form2_ui.py`**（REQ 模块/静态）＋ **`verify_form2_data_path.py`**（T3 数据路径 D1–D11）＋ **`verify_form2_e2e.py`**（设备侧 4 项机器可证层 E1–E12）＋ **`verify_form2_input.py`**（输入页四态 I1–I6＋视觉 token S1–S3）＋ **`verify_form2_api.py`**（M7 直连 API A1–A5）＋ **`verify_fr16.py`**（FR-16 六块 F1–F7）＋ **`verify_upload_e2e.py`**（S6 上传后 E2E 可执行部分 U1–U6）＋ **`verify_cloudfunction_bundle.py`**（云函数自包含 vendor 一致性＋运行），互不代判、MUST NOT 用形态①代判；E2E MUST NOT 冒充真机目视/触屏/跨应用粘贴/抓包。字段唯一真源＝运行时 `~/.workbuddy/skills/foggy-requirement-disambiguator/contract.json`；仓内 `docs/design/pc-ui-contract.md` 为 `pc-ui/2.0` 规格镜像。

## 一、现行资产台账

| # | 路径 | 用途 | 性质 |
|---|---|---|---|
| 1 | `tests/INDEX.md` | 本台账 | 治理 |
| 2 | `tests/verify_pc_ui.py` | **仓内独立验收**（轨道 U＝`pc-ui/2.0` 门禁 U1–U14；轨道 R＝原判据历史留痕，不参与 RC） | 可执行 |
| 3 | `tests/evidence-a1-a7.md` | U 轨 `pc-ui/2.0` 门禁明细 + R 轨历史（由 #2 生成，勿手改） | 证据 |
| 4 | `tests/lint_docs.py` | 仓内最小 lint（L01–L08，含存量豁免清单） | 可执行 |
| 5 | `tests/lint-output.snapshot.md` | lint 输出快照（确定性，第三方逐字比对） | 证据 |
| 6 | `tests/platform-lint-output.txt` | **平台** `doc-md-governance/scripts/lint.py` 全仓 37 份 md 输出（0 ERROR / 18 WARN） | 证据 |
| 7 | `tests/evidence-pointer-audit.md` | A 类 6 处指针对账 + 三消费方语义比对 | 证据 |
| 8 | `tests/evidence-manifest.md` | M-08 数字→命令→输出锚清单 + 口径声明 | 证据 |
| 9 | `tests/evidence/pc-ui-a.html` | U4 产物锚 A（19,407 B，2.0 重生成） | 证据 |
| 10 | `tests/evidence/pc-ui-b.html` | U4 产物锚 B（19,390 B，2.0 重生成） | 证据 |
| 11 | `tests/evidence/s10-original-failure.txt` | S10 原始失败输出与修正 diff（P-08 补证） | 证据 |
| 12–17 | `tests/fixtures/gficp-*.html`（6 份） | 硬编码 HTML 成品页＝**结构逆向来源 / 规划与实现参考**；不进运行时链路 | 存量 |
| 18 | `tests/fixtures/gficp-dashiju-vars.json` | 30 键变量数据模型（历史上源自 `pc-ui/1.0` 的 32 键契约；现仅结构逆向参考，不进运行时链路） | 存量 |
| 19 | `tests/verify_form2_ui.py` | **形态②独立验收**（`gfig-ui/2.0`；Node 驱动真实 JS 模块验证 REQ-01～REQ-10 可机检项＋静态契约隔离审查）；MUST NOT 用形态① `verify_pc_ui.py` 代判 | 可执行 |
| 20 | `tests/precommit_gate.py` | **提交前硬闸 FIG-001**（`local-git-toolchain` 契约绑定实例）：`--mode full`／`--hook` 只读／`--post` 自检三形态 | 可执行 |
| 21 | `tests/hooks/pre-commit` | **pre-commit 薄壳钩子**（随仓版本化，`core.hooksPath=tests/hooks`；只透传闸脚本退出码） | 可执行 |
| 22 | `tests/verify_form2_data_path.py` | **形态②数据路径独立验收**（T3）：M5/M6/M7/errors/本地云函数，D1–D11；MUST NOT 与 `verify_form2_ui.py` 或形态①互相代判 | 可执行 |
| 23 | `tests/verify_form2_e2e.py` | **设备侧 4 项机器可证层 E2E**：Node mock 微信 Page/wx trap，驱动 onLoad→手势→复制全链路，E1–E12；MUST NOT 冒充真机目视/触屏/跨应用粘贴/抓包 | 可执行 |
| 24 | `tests/verify_form2_input.py` | **输入页四态与视觉 token 验收（E 段新增）**：Node mock 驱动 input.js/flow.js/index.js，I1–I6 四态/事件通道/导航点选/零跳转；S1–S3 token 集中定义与无硬编码扫描；不冒充真机交互 | 可执行 |
| 25 | `tests/verify_form2_api.py` | **M7 直连 API 验收（S4 新口径）**：注入 mock key/transport 验证 key 缺失显式报错、请求构造、9 卡契约符合性、零泄露、默认 local 未被污染，A1–A5；不发真实网络、不替代真 key 现场联调 | 可执行 |
| 26 | `tests/verify_fr16.py` | **FR-16 异步审批承重墙验收**：Node 驱动真实 `governance/approval-store.js`，六块＋验收五条 F1–F7（状态机/非闸/版本绑定/快照/Revalidate/超时/幂等）；MUST NOT 用 mock 替身冒充实现 | 可执行 |
| 27 | `tests/verify_upload_e2e.py` | **S6 上传后 E2E 可执行部分**：云端同契约回归＋FR-16 审批链＋幂等＋可回滚 U1–U6；物理上传按钮/真机 4 项/真 key 注入属人工验收、非闸、不计入 >2 闸 | 可执行 |
| 28 | `tests/verify_cloudfunction_bundle.py` | **云函数自包含一致性闸**：vendor 依赖按同步脚本同变换后 sha256 比对＋engine 齐备＋index.js 自包含＋runtime 6/9/12；部署前 MUST 先跑 `scripts/sync-cloudfunction-deps.js` | 可执行 |
| 29 | `scripts/sync-cloudfunction-deps.js` | **云函数依赖同步生成端**（FESM L-4.1 同源）：从真源 pages/index 同步到 cloudfunctions/generate/vendor，回读校验＋manifest；部署前置，禁手工改 vendor | 可执行 |
| 30 | `scripts/verify_cloud_generate_sync.py` | **云端下载包/本地包只读一致性校验器**：支持 strict（9 文件）与 functional（跳过 manifest 时间戳）两模式，检查 require 自包含性；不部署、不读凭据；供 CloudBase 工作包幂等判定与复测使用 | 可执行 |

> fixtures 计数口径：**6 份 HTML + 1 份 JSON = 7 个文件**。

## 二、验收清单（现行 U 轨 `pc-ui/2.0`；原判据见 `evidence-a1-a7.md` 轨道 R，不参与门禁）

| ID | 判据（`pc-ui/2.0`） | 期望 | 取证 |
|---|---|---|---|
| A1 | 唯一 `schema_version=pc-ui/2.0`；33 键（含 `FALLBACK_OPTIONS`）；字段真源=`runtime` | PASS | U1 |
| A2 | 模板 33 活占位符 == 契约键集，含 `FALLBACK_OPTIONS`，五区块按基准顺序 | PASS | U2 / U5 |
| A3 | `--schema` 与运行时 33 键逐字一致；显隐由 CSS class 驱动 | PASS | U3 |
| A4 | 同一模板换数据 → 输出改变，差异仅落被改占位符位 | PASS | U4 + 产物锚 |
| A4′ | 同一数据换模板 → 输出改变 | PASS | U11 + 变体模板 `tests/templates/pc-ui-variant.html`；产物锚 `tests/evidence/pc-ui-a-variant.html` |
| A5 | 流程指向新契约；三消费方语义比对完成 | PASS | U5 + `evidence-pointer-audit.md` |
| A6 | 6 份 HTML 不进运行时链路 | PASS | U6 |
| A7 | 纯文本全转义 + 白名单危险标签拦截 + 残留 0 + 确定性 | PASS | U7 |
| **A8（M-09）** | **3 列 × N 行（6/9/12 格）、size↔行数映射、主位＝列 2 全列、备位＝列 1+3、第 4 列无残留、轴向定向 R1–R3、生成范围＝只生成可见行** | PASS | U8 |
| **A10** | **无悬空占位符：`sections` 每段占位符 ⊆ 顶层键集合，且顶层键均被 sections 或元信息覆盖** | PASS | U10 |
| **A11（A4′）** | **同数据换模板 → 输出随之改变** | PASS | U11 |
| **A12（形态机检）** | 运行时渲染器按 `content_form` 前置校验：格位成品文本／兜底分节正文／诊断量化措辞与依据标记／风险分行／输入忠实，违反 `RC=2` | PASS | 技能 `verify.py` S12 负向 2/2 被拒 ＋ 仓内 U4/U7 负例已合规 |
| **A9（分层）** | **运行时 Skill 只留身份/流程/结构/机制/真源声明，不含设计时考证（机制语境「逐字节一致／渲染字节比对／条款订正」属豁免）** | PASS | U9 |
| **A13（2.0 互斥）** | **单格选项渲染含 `data-mutex=single` 互斥组，同格选中互斥、跨格不串** | PASS | U12 |
| **A14（2.0 兜底）** | **`FALLBACK_OPTIONS` 非空独立渲染；与 `FALLBACK_TEXT` 双空拒绝** | PASS | U13 |
| **A15（2.0 fail-closed）** | **缺版本／旧版本／非法 size／越界生成／选项不足均非零退出** | PASS | U14 |

> **现行结果（2026-11-18 D1 收口）**：`python tests/verify_pc_ui.py` → `R-FAIL=5(定性5) U-FAIL=0 RC=0`；U1–U14 全过。**轨道 R（原 v0.7.0 判据）**：A1/A2/A3/A5/A7 共 5 项 FAIL，全部定性「判据需修订」，仅历史留痕、不参与 RC。原 19 项断言（V01–V19）已归档。

## 三、口径声明（M-08）

| 口径 | 结果 |
|---|---|
| 仓内 `tests/lint_docs.py` | RC=0 / **0 ERROR / 0 WARN**（含 14 份存量显式豁免） |
| 平台 `doc-md-governance/scripts/lint.py` | RC=0 / **0 ERROR / 18 WARN**（**37 份 md**；M-08 执行前基线 31 份） |
| Skill 内部 `verify.py` | 12/12 PASS，**仅作自检，不代判仓内 A1–A7** |
| 仓内验收（形态①） | `verify_pc_ui.py`：R-FAIL=5（定性 5）、U-FAIL=0、RC=0 |
| 仓内验收（形态②） | `verify_form2_ui.py`：F2-FAIL=0、RC=0（REQ-01～REQ-10 可机检项；设备侧 4 项属 S3 待验，MUST NOT 冒充全量通过） |
| 提交前硬闸（FIG-001） | `precommit_gate.py --mode full`（add 前预跑）→ `--hook`（钩子只读）→ `--post`（提交后自检）；负向实证 2026-11-12 通过 |

三者口径不同，MUST NOT 混称「全仓 0 WARN」；形态①／形态② 契约不同，MUST NOT 互相代判；闸三形态不替代 11 道门禁。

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
