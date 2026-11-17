---
title: ADR-002 · 形态① 四层资产落点与可复现验证夹具
id: fig-adr-002-pc-skill-asset-placement
type: decision
asset_class: doc
domain: asset-governance
status: accepted
level: v1.0
version: 1.2.0
language: zh-CN
owner: ben
updated_at: 2026-11-18
tags: [ADR, 真值源, 四层解耦, 垂直切片, 形态①, D6]
---

# ADR-002 · 形态① 四层资产落点与可复现验证夹具

> **v1.2.0 现行口径订正（2026-11-18，D1 收口 · ben 裁定选 A）**：本 ADR 的落点决策（D6 留壳换芯、四层资产落技能目录域、本仓不承载运行时）**不变**；但契约版本口径已换版——**现行唯一 `schema_version = pc-ui/2.0`（33 键、`FALLBACK_OPTIONS`、单格互斥、fail-closed），字段真源在运行时 `~/.workbuddy/skills/foggy-requirement-disambiguator/contract.json`（`definition_holder: runtime`）**，仓内 `docs/design/pc-ui-contract.md` 降为规格镜像/决策记录。`pc-ui/1.0`（含更早 `pc-grid/1.0`）标 `superseded`，仅作历史。下方 §一～§四（v1.0.0 决策记录）与 §五中「现行唯一 = pc-ui/1.0」等表述均为**当时口径**，MUST NOT 据此判现行契约；以本订正与 `pc-ui-contract.md` v2.0.0 为准。D1 四步与五项判据见 `docs/design/form2-module-organization.md` §7。

> **结论前置（2026-11-10，ben 发令；v1.1.0 补订）**：形态① 的**四层运行时资产落在技能目录域**，本仓不承载引擎实现。本仓持有三类非运行时资产：① **规格真值源** `docs/design/pc-ui-contract.md`（`pc-ui/1.0`，已取代 `pc-grid/1.0`，见 §五补充条款）；② **可复现验收资产** `tests/verify_pc_ui.py` + `tests/evidence-a1-a7.md`；③ **决策与指针**（本 ADR、`engine/README.md`、`docs/design/asset-pointer-inventory.md`）。D-B 改为 P1/P2 优先级，D-D 验证资产入 `tests/`。**D6 已按事实裁定为留壳换芯**（技能名 `foggy-requirement-disambiguator` 未变、原位重建），具体落点登记于 §五；不重开 ADR。

> **v1.1.0 修订说明**：v1.0.0 的 D-C②「新写模板」与「12 键 `pc-grid/1.0`」已被 ben 后续发令「以仓内 PC UI 为基准逆向提炼、硬删旧 Skill、新建 Skill」覆盖。为避免双真源，本 ADR 按 M-01 走**变更流程**：`pc-grid/1.0` 规格与 12 键切片资产整体归档至 `_archive/20261110-pc-grid-v070/`（标 `superseded`），现行唯一 `schema_version = pc-ui/1.0`。§一～§四保留为 v1.0.0 决策记录（历史，非现行契约依据），现行口径以 §五为准。

## 一、背景与待解冲突

> **历史边界**：§一～§四是 **v1.0.0 决策记录**，其中的 `pc-grid/1.0`、12 键夹具、`tests/verify_pc_grid.py`、19 项断言、A 类 6 处「待 D6 处置」等表述**均已过时**，仅保留作决策溯源。**现行口径一律以 §五补充条款 A 为准**（`pc-ui/1.0`、D6 留壳换芯、A 类 6 处已标注）。MUST NOT 据 §一～§四判定新 Skill。

- `docs/design/miniprogram-ui-spec.md` v0.6.0 定稿四层解耦（数据模型 / UI 视图模板 / 渲染器 / 流程），但只定了层职责，**未定四层资产的落盘位置**；`engine/` 实测仅 `README.md`，新版实现无落盘实体。
- `engine/README.md` 有两项硬约束：本仓 `engine/` **MUST NOT 复制或内嵌引擎实现**（防双真源）；真值源迁仓属阶段 2、MUST 另立 ADR 后方可执行。
- 复盘实测：仓内零脚本，`lint.py`／19 项断言清单／输出快照均不在仓内，「19 项断言全过」为日志自述、第三方不可复跑；A1–A6 中的 A3 需调用仓外 `render.py`，A6 指向不管辖 `tests/fixtures/` 的 `docs/INDEX.md`。
- 若四层资产落下仓内 `engine/`（D-A①）：需撤销上述 MUST NOT、关闭决策项 6、另立迁移 ADR，改动面大。
- 若四层资产落技能目录（D-A②）而验证资产落仓内 `tests/`（D-D①）：第三方复跑仍需仓外 `render.py`，形成「形式可复跑、实质不可复跑」。

**本 ADR 的核心任务**：在选 D-A② 的前提下，同时消解「不复制引擎实现」与「仓内可复跑」的对立。

## 二、决策

### D1（D-A②）· 落点与三层关系

| 层 | 资产 | 真值源位置 | 本仓角色 |
|---|---|---|---|
| 运行时（四层） | 契约 schema、UI 视图模板、渲染器、流程文件 | **技能目录域**（具体路径随 D6 裁定） | 不承载，只持指针 |
| 规格 | `pc-grid/1.0` 契约定义（字段/类型/必填/样例/校验口径/三向白名单） | **仓内** `docs/design/pc-grid-contract.md`（唯一权威源） | 持有 |
| 验证 | 最小契约样例、最小模板、两份数据、机制壳夹具、断言与 lint 脚本、golden 产物 | **仓内** `tests/` | 持有 |
| 治理 | 本 ADR、指针台账、索引 | 仓内 `docs/` | 持有 |

- **规格 ↔ 实现是单向派生关系，不是双真源**：技能目录的运行时 schema MUST 由 `pc-grid-contract.md` 派生；契约变更 MUST 先改本仓规格文档。
- 本仓 `engine/` 的 MUST NOT 约束**保持不动**；`engine/README.md` 只更新指针内容（指向本 ADR、规格文档、验证夹具），不改指为「引擎实现已迁仓」。

### D2 · 机制壳真值源与仓内测试夹具的复现方式

- **机制壳真值源**：`~/.workbuddy/skills/gficp-grid/render.py`（v0.1.0，stdlib-only）的**通用机制**——`--data/--template/--output/--schema` CLI、`{{KEY}}` 替换、关键占位符漏填告警、残留占位符扫描、输出目录自动创建。GFICP 专有部分（`SCHEMA` 38 键、`GRID_SIZE_CLASS` 9/12 → `COL_4_VISIBLE` 显隐）整体不进入 `pc-grid/1.0`。
- **仓内夹具不是源码复制**：`tests/fixtures/pc-grid/render_pc_grid.py` 是依 `pc-grid/1.0` **独立实现的最小等价机制壳**，明确标注为「测试夹具／派生物，不进运行时链路」。因此不违反 `engine/README.md` 的防双真源约束。
- **一致性锚（防夹具与真值源漂移）**：夹具 MUST 在四项行为上与 `render.py` 对齐（CLI 契约、替换语义、残留扫描、漏填告警），由 `tests/verify_pc_grid.py` 逐项断言；夹具额外实现 `html.escape` 转义（新契约要求，旧渲染器无）。
- **可回滚副本**：旧 `render.py` **保持原文件不动**（本轮不写技能目录），即为天然可回滚副本；其 SHA-256 记录于 `tests/INDEX.md`，由断言校验未被改动。MUST NOT 直接删除或覆盖旧 `render.py`（对齐 `miniprogram-ui-spec.md` §1.8.4）。
- **第三方复跑**：`python tests/verify_pc_grid.py` 只依赖仓内文件与 Python 标准库，不访问 `~/.workbuddy/skills/`；产物确定性（无时间戳注入随机性），golden 入库可逐字比对。

### D3（D-B②）· 形态顺序改优先级

- 撤销 v0.6.0「① 完成 Skill 替代后才推进 ②」的**串行定稿**，改为 **P1（形态① Skill）／P2（形态② 小程序）优先级**。
- 依据：两形态的数据契约显式 MUST NOT 混用、UI 形态不同、无共享运行时依赖（② 用 `normalize()` + swiper，不消费 `render.py`），串行是**资源聚焦约束，不是技术依赖**。
- 同步点：`miniprogram-ui-spec.md` 结论前置、§1.9.1、D6、§十修订记录共四处（v0.7.0 已落地）。
- ② 的启动条件不再绑定 ① 的完成；② 规格仍冻结（D1/D2/D3/D6 待裁定），P2 表示优先级不代表放行实现。

### D4（D-C②）· 新写模板

- 新 PC 模板**新写**，不改造旧 `template.html`；旧 `template.html` 与 6 份硬编码 HTML 成品页定位为「UI 视图模板规划与实现参考」，既非模板基线、亦非废品、不进运行时链路。
- 依据：去旧 5 区块 + 按新版九宫格重写实质接近重写；改造复用会携带旧 38 键残留风险，并把 ① 绑定在身份裁定上。
- 本决策**推翻 v0.6.0 的「改造复用」定稿**，认定为破坏性修订，已同步 7 处并追加 0.7.0 修订记录。

### D5（D-D①）· 验证资产入仓

- 断言脚本 `tests/verify_pc_grid.py`、lint 脚本 `tests/lint_docs.py`、断言清单 `tests/INDEX.md`、lint 输出快照 `tests/lint-output.snapshot.md` 全部落 `tests/` 并登记台账。
- **原「19 项断言／17 WARN 基线」口径作废**：原脚本不在仓内、断言清单不存在、输出快照不存在，无法复现。本 ADR 以仓内**可复跑的 19 项断言 + lint 0 ERROR / 0 WARN**为新基线，并在 `tests/INDEX.md` 逐项列明断言 ID、期望值、取证方式。
- `docs/INDEX.md`（K2）只索引 `docs/` 下 `.md`；`tests/` 由 `tests/INDEX.md` 独立登记，两者边界在各自文首声明，避免 A6 那种「判据指向错误台账」的复发。

### D6 残余依赖（v1.0.0 历史记录；已由 §五补充条款裁定）

- 本节为 v1.0.0 时点的历史表述。v1.1.0 补充条款已按事实裁定 **D6 = 路线 1 留壳换芯**，具体落点与指针处置见 §五。
- 路线 2 的退役动作如将来启用，仍须另立 ADR，含归档方式 / 兼容指针 / 观察期 / 回滚口径四项（对齐平台既有退役先例）。

## 三、后果与风险

| 类型 | 内容 |
|---|---|
| 收益 | 不触碰 `engine/` 硬约束；不写仓外即可拿到「改数据改变页面」硬证据；第三方零依赖复跑；① 与 D6 解耦、可立即推进 |
| 代价 | 仓内多一份机制壳夹具（派生物），需一致性锚持续维护；规格与运行时 schema 存在派生同步义务 |
| 风险 | 夹具与技能目录真值源行为漂移 → 由一致性锚断言 + 每次契约变更同步夹具缓解 |
| 风险 | D6 长期未裁定 → 运行时资产始终无落盘实体 → 补充条款登记路径前，MUST NOT 提前把指针改成悬空目标 |
| 回滚 | 旧 `render.py`／`template.html` 本轮未改动；仓内新增文件可整目录回退；本 ADR 可标 `superseded` |

## 四、引用关系（v1.0.0 历史）

- 上位：`docs/design/miniprogram-ui-spec.md` §1.9（四层解耦，唯一真源）、`engine/README.md`（真值源指针）、`CONTRIBUTING.md`（提交门禁与事件驱动自动提交口径）。
- 下位（v1.0.0 时点）：`docs/design/pc-grid-contract.md`（已归档）、`docs/design/asset-pointer-inventory.md`（指针台账）、`tests/INDEX.md`（验证资产台账）。
- 同类互引：`docs/decisions/ADR-001-license-posture.md`（决策档格式）。

## 五、补充条款 A（2026-11-10，v1.1.0 · 现行口径）

> 本条是 M-01 / M-02 的落点，**优先级高于 §一～§四**；不重开 ADR。

### A.1 D6 裁定：路线 1 留壳换芯（事实登记）

| 项 | 值 |
|---|---|
| 技能身份 | **沿用 `foggy-requirement-disambiguator`**，`name` / `trigger` / 装载契约不变 |
| 具体落点 | `C:\Users\ben\.workbuddy\skills\foggy-requirement-disambiguator\`（原位重建） |
| 旧版处置 | v0.1.0 全量归档至 `C:\Users\ben\.workbuddy\skills\_archive\20261110-gficp-grid-retired\`（6 原件 + `_MANIFEST.md`，实测 61,302 B） |
| 消费方 | `work-mgmt` / `work-mgmt-create-task` / `prompt-workbench` 装载名零悬空；语义比对见 `tests/evidence-pointer-audit.md` |
| 退役 ADR | **不需要**（未走路线 2） |

裁定依据：ben 发令「硬删 Skill，新建 Skill」且执行结果为「技能名未变、原位重建」；按「事实即裁定」登记，不再回溯征询。

### A.2 契约换版：`pc-grid/1.0` → `pc-ui/1.0`

| 项 | 旧（已 superseded） | 现行 |
|---|---|---|
| `schema_version` | `pc-grid/1.0` | **`pc-ui/1.0`** |
| 键集合 | 12 个 `PCG_*` | 32 键（M-09 由 38 键裁剪第 4 列而来） |
| 区块 | 禁 5 区块 | 五区块（基准 h3 实测顺序） |
| 值形态 | 全部纯文本、全量转义 | 纯文本转义 + `GUIDE_TABLE` 唯一 `trusted_html` 白名单（配危险标签拦截，见 `pc-ui-contract.md` §六） |
| 显隐规则 | 退役 | 按基准保留 `GRID_SIZE_CLASS` → `COL_4_VISIBLE` |
| 规格真值源 | `_archive/20261110-pc-grid-v070/pc-grid-contract.md` | **`docs/design/pc-ui-contract.md`** |

**换版理由**：用户裁定「之前所有输入、设置都是待订正对象」「以当前仓 PC 端 UI 视图为基准逆向提炼」。`pc-grid/1.0` 是上一轮自建最小测试夹具契约，非从基准逆向得出；`pc-ui/1.0` 与基准一致。单向派生链：`pc-ui-contract.md`（规格）→ 技能目录 `contract.json`（运行时副本）→ `render.py --schema`。

### A.3 指针处置（M-02 台账标注）

留壳换芯 → **A 类 6 处无需改指，仅标注「契约已换版至 `pc-ui/1.0`」**。逐处状态与对账见 `docs/design/asset-pointer-inventory.md` §二 A 类表与 `tests/evidence-pointer-audit.md`。B 类史实 5 处 / C 类归档 1 处 / D 类身份提及，按「迁移存量正文不改」不动。MUST NOT 提前改指为不存在的退壳落点。

### A.4 验收与证据（M-03 / M-08）

- 现行验收：`tests/verify_pc_ui.py`（A1–A7 双轨）→ 轨道 R 5 项 FAIL 全部定性「判据需修订」、A2/A3/A5 未标已完成；轨道 U 9/9 PASS；明细 `tests/evidence-a1-a7.md`。
- 数字证据锚：`tests/evidence/pc-ui-a.html`(9963 B) / `pc-ui-b.html`(9885 B)；逐项命令与输出见 `tests/evidence-manifest.md`。
- 平台 lint 口径：仓内 `tests/lint_docs.py` 为 0 ERROR / 0 WARN；平台 `doc-md-governance/scripts/lint.py` 全仓 **37 份 md** 为 **0 ERROR / 18 WARN**（输出存 `tests/platform-lint-output.txt`）。两者口径不同，MUST NOT 混称。
- Skill 内部 `verify.py` 12/12 仅作自检，**不代判**仓内 A1–A7。

## 六、补充条款 B（2026-11-11 · 技能改名）

- **裁定（ben）**：平台技能由 `gficp-grid` 改名为 **`foggy-requirement-disambiguator`**，中文名「**模糊需求消歧器**」／英文 **Foggy Requirement Disambiguator**。命名语义：「模糊需求」＝说不清、多目标矛盾、信息缺失的输入；「消歧」＝生成多个完整方案、让用户自己消除歧义；「器」＝工具。
- **对 §五 补充条款 A 的影响（append-only 订正，不改写原文）**：A 中「技能身份**沿用 `gficp-grid`**」「D6＝留壳换芯（技能名不变、原位重建）」的**「技能名不变」部分已被本条款取代**——**壳（机制壳：stdlib-only 渲染器 ＋ 占位符模板 ＋ 五区块）仍沿用，技能身份名不再沿用**。留壳换芯的事实与验收证据不受影响。
- **落点**：现行目录 `~/.workbuddy/skills/foggy-requirement-disambiguator/`；改名前的 `gficp-grid` 目录原样快照归档至 `~/.workbuddy/skills/_archive/20261111-gficp-grid-renamed/`（9 件 / 57,814 B ＋ `_MANIFEST.md`），**不参与装载**。
- **不留兼容件**：旧技能名**不保留为别名**，仓内现行指针、仓外 3 消费方（`work-mgmt` / `work-mgmt-create-task` / `prompt-workbench`）与技能治理登记（`find-skills-local` 的 `INDEX.json` / `fesm-config.json` / `INDEX.md`）一律改指新名；**历史陈述不改写**（CHANGELOG 旧条目、`context-analysis-2026-08-26.md`、归档路径 `_archive/20261110-gficp-grid-retired/`）。
- **同步范围**：仓内 36 行指针 ＋ 仓外 4 文件 ＋ 治理登记 3 处 ＋ 验收脚本默认路径 `tests/verify_pc_ui.py` `DEFAULT_SKILL`；实测改后仓内验收 U 轨 11/11 PASS、技能自检 12/12 PASS。
- **M-03 裁定（补记）**：轨道 R 的 A2／A3／A5 三项 FAIL **定性为「判据需修订」**（判据对象已从 `pc-grid/1.0` 的 12 键自建夹具换版为 `pc-ui/1.0` 的 32 键 PC UI 逆向契约），**非「实现需返工」**；现行轨道 U 全过即实现证据。
