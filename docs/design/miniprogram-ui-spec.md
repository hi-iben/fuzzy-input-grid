---
title: 微信小程序前端 UI 可开发规范 · 九宫格结果浏览 + 单卡视图 + 输入视图
id: fig-miniprogram-ui-spec
type: spec
asset_class: doc
domain: ui-design
status: active
level: v1.0
version: 1.1.0
language: zh-CN
owner: ben
updated_at: 2026-11-23
tags: [小程序, 前端, 交互规范, 手势, 数据契约, 接口预留, 九宫格, 实体边界]
---

# 微信小程序前端 UI 可开发规范

> **结论前置**：小程序端**只有九宫格**，没有九宫格之外的界面、功能或实现。本文定义「模糊输入 → 3 个主结果 + 6 个备选（共 9 张完整输入卡）→ 上下滑动切主结果 / 左右滑动切备选 → 复制当前内容」这条链条的可开发规格。卡片底部**只有复制按钮**，无「下一步」及任何下游消费入口。数据格式（§二）是唯一事实源。
>
> **v1.0.0 口径订正（2026-11-19，ben 裁定 C1 回写规格）**：上句「只有九宫格／无九宫格之外界面」自本版起改为**「唯一功能域仍是九宫格结果浏览，但界面形态新增『单卡结果视图』与『独立输入视图』两处承载」**——二者只呈现同一 `gfig-ui/2.0` 九卡数据、不引入诊断/建议/下游消费等新功能域。历史正文保留如上不回改；现行口径以 §三／§四／§八 REQ-11～13 为准。视觉层（颜色/字号/圆角）自本版纳入本文范围（原「明确不做：视觉美化」作废），「是什么」以本文为唯一真源，plan §10 只持指针。 决策理由见 `decisions/ADR-003-form2-ui-view-decision.md`。
>
> **形态① 契约现行口径订正（2026-11-18，D1 收口）**：下文凡述形态① 为 `pc-ui/1.0`／32 键／「规格唯一真值源在仓内」者，均为当时（v0.8.0）历史表述。现行形态① 契约＝**`pc-ui/2.0`（33 键、`FALLBACK_OPTIONS`、单格互斥、fail-closed）**，字段真源＝运行时 `~/.workbuddy/skills/foggy-requirement-disambiguator/contract.json`，仓内 `pc-ui-contract.md` 为规格镜像；`pc-ui/1.0` 标 `superseded`。形态② `gfig-ui/2.0` 的隔离结论不变——两契约仍 MUST NOT 混用。详见 `pc-ui-contract.md` v2.0.0 与 ADR-002 v1.2.0 订正。
>
> **实体边界（2026-11-10 三次订正）**：**平台 Skill `gficp-grid` 不是当前项目，且是准备弃用的旧版**（用户裁定）；其九宫格实现模式、处理流程、兜底、UI 视图均与新版不同，MUST NOT 作为新版基线。当前项目处于半开发状态，**确实存在占位符 UI 视图模板**：`~/.workbuddy/skills/gficp-grid/template.html`（11,348 B、37 个活占位符）＋ `render.py` 渲染器；但该模板**从未迁入源目录，也未迁入本仓**。源目录与本仓内的是该模板的**渲染产物**（**6 份硬编码 HTML 成品页**）＋ **1 份 30 键变量 JSON** `gficp-dashiju-vars.json`，合计 7 个文件。小程序 MUST NOT 复用任一旧版界面、数据规范与实现。
>
> **换芯不是全弃（v0.8.0 修订，历史口径）**：采用**四层解耦 ＋ 按仓内 PC UI 基准逆向重建**；旧 Skill 6 件已全量归档，原位重建 8 件。6 份硬编码 HTML 定位为「结构逆向来源 / 规划与实现参考」（既非模板基线亦非废品、不进运行时链路）。（当时表述：PC 端唯一规格真值源＝`docs/design/pc-ui-contract.md`、`pc-ui/1.0`；`pc-grid/1.0` 已标 `superseded` 归档。落点、D6 裁定与契约换版＝`ADR-002` §五补充条款。**现行口径见本节首订正注：`pc-ui/2.0`、真源在运行时。**）唯一真源见 §1.9。
>
> **实例化形态与优先级（v0.7.0 撤销串行定稿，v0.8.0 沿用）**：① Skill（输出 PC 端网页模板）＝**P1**；② 小程序（本规范）＝**P2**。两形态数据契约隔离、无共享运行时依赖（② 不消费 `render.py`），故这是**资源聚焦约束，非技术依赖**；② 的启动不再绑定 ① 完成，P2 表示优先级不代表放行实现。`pc-ui/1.0` 与 `gfig-ui/2.0` 两套并行、MUST NOT 混用。决策依据见 `ADR-002`；架构唯一真源见 §1.9。

## 一、版本基线与订正记录

### 1.1 版本基线（2026-11-10 实测）

| 资产 | 版本 / 时点 | 实测依据 |
|---|---|---|
| 旧版 Skill `~/.workbuddy/skills/_archive/20261110-gficp-grid-retired/SKILL.md` | **v0.1.0（唯一声明版本）· 准备弃用** | frontmatter `version: 0.1.0`；全文无 Changelog、无第二处版本号。用户 2026-11-10 裁定为旧版、待弃用 |
| 引擎历史件 `_archive/20260630-engine-history/gficp-engine-refined.md` | 归档命名 2026-06-30，归档动作 2026-11-09 | 归档 `_manifest.md`；「A1 必须为修改后原始输入、其余格为成品」 |
| skills 仓 Git 提交 | `f6bf0c6`（2026-07-16 纳管）、`3722b6e`（2026-10-30 收敛） | `git log -- gficp-grid` 仅 2 次，均为仓库治理，非引擎版本变更 |
| 目标仓 `fuzzy-input-grid` | `[0.1.0] - 2026-11-07` | `CHANGELOG.md` 明示「aligned with gficp-grid SKILL.md v0.1.0」 |
| 本规范 | v0.8.0 | 本文件 frontmatter |

**结论**：旧版 Skill **没有语义化版本号（SemVer）演进序列，也没有 Changelog**；且已被用户裁定为「准备弃用的旧版」。所谓「版本演进」目前只是三条可核事实：① 规则形态从历史件的「A1 占格保留原话」演进为 Skill 的「锚点不占格、9±3 格全成品」；② 资产治理事件时间线（07-16 纳管 → 08-26 语境分析 → 11-07 建仓）；③ **新版九宫格实现尚无落盘实体**（全盘 15 个 GFICP 资产中，最新 mtime 为 11-09 的迁移副本，无新版实现文件）。本规范**不锚定旧版 Skill v0.1.0**，只把它当作已弃用的历史参照；新版实现模式、处理流程、兜底与 UI 视图均待定义。

> **易混点（MUST NOT 误引）**：`docs/research/context-analysis-2026-08-26.md` 中的 `1.2.0 → 1.3.3` 是 **task-closure**（任务闭环技能）的版本演进，**不是引擎 foggy-requirement-disambiguator 的版本**。二者同处一段历史叙事，历史上已发生过指针错指事件。

### 1.1.1 当前项目 PC 端的版本演进（2026-11-10 实测）

> 上表是**平台 Skill** 的版本基线；下表是**当前项目自身**的 PC 端资产，二者分属不同实体，MUST NOT 合并计算版本号。

| 时点（源目录 mtime） | 文件 | 字节 | 格位 ID | 活占位符 | 形态 |
|---|---|---|---|---|---|
| 06-30 13:44 | `gficp-test-output.html` | 12941 | 9 | 0 | 硬编码成品 |
| 06-30 13:53 | `gficp-test-output-v2.html` | 12830 | 9 | 0 | 硬编码成品 |
| 07-06 17:52 | `gficp-v3-test.html` | 13819 | 9 | 0 | 硬编码成品 |
| 07-06 19:22 | `gficp-v4-reflection-test.html` | 12413 | 9 | 0 | 硬编码成品 |
| 07-14 20:29 | `gficp-block5-test.html` | 15409 | 16 | 0 | 硬编码成品（增第 4 列） |
| **07-15 15:49** | **`gficp-dashiju-requirement.html`** | **20526** | **16** | **0** | **最后版本 PC 端 UI 基线** |
| 07-15 15:49 | `gficp-dashiju-vars.json` | 5980 | — | — | 配套 30 键占位符数据模型 |

**演进结论（2026-11-10 二次订正；v0.7.0 计数订正）**：上表 7 行＝**6 份硬编码 HTML 成品页 + 1 份 30 键变量 JSON**（`gficp-dashiju-vars.json` 是数据模型，不是 HTML、不含 DOM）。**这 6 份 HTML 是硬编码渲染产物**（去注释后活占位符全为 0），按时间从 9 格演进到 16 格 ID（3×3 → 3×4 含隐藏第 4 列），并增加区块 5（误读风险清单）。但**这不等于「当前项目没有占位符 UI 视图模板」**——模板 `template.html`（37 活占位符）与渲染器 `render.py` 真实存在于 Skill 目录，由 06-30 / 07-14 记忆实证（见 §1.6）。二者是「模板 + 数据 → 渲染产物」的关系，产物被固化保存、模板留在 Skill 目录未随迁。当前项目的半开发状态体现在：**模板与产物分处两地、模板未纳入本仓版本管理**。

### 1.2 前轮订正（概念错误）

| # | 前轮错误 | 订正后 |
|---|---|---|
| 1 | 把平台 Skill 的 `template.html`（PC 网页 `<div>` 网格 + `onclick` 复制）当作「小程序前端已有实现 / 可作规格基线」 | **PC 界面 ≠ 小程序界面**，且该 Skill **不是当前项目**（见 §1.5）。技术栈、事件模型、手势模型三者均不同；小程序端 wxml / wxss / app.json 实测为 0 |
| 2 | 「UI 非 0」「照 `template.html` 迁移即可」 | 撤销。小程序界面须新建，且**不得套用当前项目 PC 端基线（`dashiju-requirement.html`）或 Skill 模板的界面、数据规范与实现**（见 §1.3 / §1.5） |
| 3 | 「必须先等云函数，UI 才能动」 | 数据消费契约可先于云函数定义；云函数 MUST 按 §二 产出，UI 可用本地样例联调 |

### 1.3 本轮订正（2026-11-10 用户澄清）

| # | 澄清 | 落地 |
|---|---|---|
| 2 | **小程序只有九宫格**，无九宫格之外的 UI 及所承载功能与实现；不能直接套 PC 端现有 UI、数据规范与实现 | §二 另立独立契约 `gfig-ui/2.0`，**MUST NOT** 复用当前项目 PC 端基线的 30 键数据模型与渲染产物、也 MUST NOT 复用**旧版 Skill** 的 `render.py --schema` 38 键与 `template.html` 5 区块（输入诊断 / 决策建议 / 兜底自答 / 误读风险 / 模糊度徽章）；§三 布局取消独立轴区与独立操作区。**此禁用仅对形态 ②（小程序）成立**；形态 ①（PC 端 Skill）按 §1.9 改造复用旧模板、复用 `render.py`，不在此限。实体区分见 §1.5 |
| 3 | **上下滑 3 个主结果（默认 3 优选结果）；每个主结果左右滑分别对应 2 个备选；3 主对应 6 备** | §2.1 横向 3 位＝`left_alt` / `primary` / `right_alt`，默认停主位；总卡片＝**3 主 + 6 备 = 9 张**。上轮 D1 歧义就此关闭 |
| 4 | **卡片底部只有复制按钮，无「下一步」**——给按钮却悬空属无效冗余，与下游消费一样当前不做 | 删除 `next-button` 组件、WXML 按钮、`onSelect` 事件与 UI 触发点；§七 把「公开接口预留」改为**纯数据出口契约，不绑定任何 UI 事件**（保留可接入能力但不产生悬空按钮） |
> **订正注（对应表内第 2 行，2026-11-19，C1；不占 ID）**：第 2 行「无九宫格之外的 UI」自 v1.0.0 限定为**「无九宫格功能域之外的 UI 及功能」**——单卡结果视图与独立输入视图只承载同一 `gfig-ui/2.0` 九卡数据的呈现与发起，不引入诊断／建议／兜底／误读风险／模糊度徽章等功能域。第 2 行的契约切断（PC 30 键／旧 Skill 38 键 MUST NOT 复用）**完全不变**。现行形态见 §三 v1.0.0 订正行与 §四 4.1。（L3-5：原以 `2-v1.0.0` 作伪 ID 破坏编号体系，改为不占 ID 的注记）

### 1.4 语义冲突复核（较前轮降级）

| # | 前轮判定 | 复核结论 |
|---|---|---|
| C1 | 「完整原始输入」vs 引擎短指令＝契约冲突，待裁定 | **降级为展示层不变量，已闭合**。诉求中「每一格都是完整原始输入，不是摘要或关键词」指的是**界面须展示每格全文**，不得只给标题 / 摘要 / 关键词标签让用户点开；与引擎产出的「成品 Prompt / 文本」并不矛盾。落为 §2.3 不变量，D2 关闭 |
| C2 | 「主结果 / 备选」二级层级 vs 协议平级 3×3 网格 | **结构已定死**（3 主 × 3 位 = 9 卡）；但协议平级 9 格如何映射为「主 / 备」仍是契约层待定义项，保留为 D1（§九） |

### 1.5 实体边界：平台 Skill ≠ 当前项目（2026-11-10 用户澄清）

**结论**：`~/.workbuddy/skills/foggy-requirement-disambiguator/` 是**平台级技能**，不是当前项目；两者的**引擎、UI 视图、卡片**均不同。前几轮把 Skill 的 `template.html` / `render.py` 当成当前项目 PC 端基线，属实体混淆，本条订正。

| 维度 | 平台 Skill `foggy-requirement-disambiguator` | **当前项目 PC 端基线**（半开发） | 小程序端（本规范） |
|---|---|---|---|
| 归属 | 用户级技能目录 `~/.workbuddy/skills/` | 本仓 `tests/fixtures/`（迁移自会话目录） | 待裁定（决策项 7） |
| 引擎 / 推理 | `SKILL.md` v0.1.0（Step 0–4，宿主 Agent 推理） | 无独立引擎；产物由 Agent 一次性生成后烘焙进页面 | 云函数（未实现） |
| 视图 | `template.html`：**37 个活占位符的真模板**（11,348 B） | **6 份硬编码 HTML 成品页**（＋1 份 30 键变量 JSON）：该模板的渲染产物，硬编码、活占位符 0 | WXML 组件（本文 §六） |
| 数据模型 | `render.py --schema` 的 **32 键** | `gficp-dashiju-vars.json` 的 **30 键**（32 键真子集） | `gfig-ui/2.0` 契约（§二） |
| 渲染链路 | `render.py` 占位符替换 → 输出 HTML | 产物已固化；**模板本体在 Skill 目录，未迁源目录 / 本仓** | `normalize()` → 数据驱动 swiper |
| 卡片形态 | 3×3 / 4×3 网格 + 5 区块 | 3×4 格位 ID（第 4 列隐藏）+ 5 区块 | 3 主 × 3 位 = 9 张全屏卡 |
| 状态 | **旧版，用户裁定准备弃用** | 历史产物，保留作需求参照 | 本规范（draft） |

**硬编码判定（2026-11-10 二次订正）**：**必须分对象回答，不能一概而论。**

- **源目录 / 本仓内的 6 份 HTML：是硬编码**（渲染产物）。三条实证：① `{{KEY}}` / `{{GRID_SIZE}}` 只出现在 `dashiju-requirement.html` 的 HTML 注释里的占位符清单说明，去注释后 6 份活占位符全为 0；② 9 格内容写死在 `<div class="cell-content" id="C_A1">…</div>`，与 `vars.json` 逐格比对 **9/9 逐字一致**；③ 30 键是 38 键真子集（Skill 多 `ROW_D` / `C_A4` / `C_B4` / `C_C4` / `C_D1–4`）。另 1 份 `gficp-dashiju-vars.json` 为数据模型，不参与 DOM 统计。
- **当前项目整体：并非全是硬编码**。`~/.workbuddy/skills/foggy-requirement-disambiguator/template.html` 实测 **11,348 B / 37 个活占位符**，配 `render.py` 构成占位符渲染管线；06-30 记忆记载为其新增 `{{DIAGNOSIS_TEXT}}` / `{{GUIDE_TITLE}}` / `{{GUIDE_TABLE}}`，07-14 记忆记载「方法 A 固化占位符填充为一等渲染管线」并实测 `fill_gficp.py` 用真实模板生成 `gficp-block5-test.html`。上轮「项目无模板、无渲染链路」是把**产物**误当成**全部资产**，本条撤销。

> **关系**：`vars.json`（数据）＋ `template.html`（模板）经 `render.py` → 固化为 `dashiju-requirement.html` 等成品页。三者同源，但模板与渲染器留在 Skill 目录、**未迁入源目录也未迁入本仓**（见 §1.6）；成品页与数据 JSON 已迁入本仓，且**改 JSON 不会改变已固化页面**。当前项目半开发状态的实质是：资产分处两地、模板未纳入本仓版本管理、且模板所属旧版 Skill 待弃用。

**对本规范的约束**：

- MUST NOT 把 6 份硬编码 HTML 当作模板基线或直接迁移；它们在**形态 ①** 中是「UI 视图模板规划与实现参考」（唯一真源见 §1.9），MUST NOT 当废品丢弃。
- **形态 ① 采用四层解耦**：按仓内 PC UI 基准**逆向重建**（v0.8.0），旧 Skill 全量归档；`render.py` 四项通用机制复用、显隐规则按基准保留、`SKILL.md` 流程逆向重写。落点与换版见 `ADR-002` §五，唯一规格真值源见 `docs/design/pc-ui-contract.md`。
- **形态 ②（本规范）按 §二 另立精简契约、只保留九宫格**；`pc-ui/1.0` 与 `gfig-ui/2.0` MUST NOT 混用。
- `gfig-ui/2.0` 与上述两套数据模型均不同：9 张卡 × `full_input`，无轴标签、无诊断 / 决策 / 兜底 / 风险字段。

### 1.6 源目录 → 本仓迁移核验（2026-11-10 实测）

**结论：源目录 38 个文件中，20 个已迁入本仓，18 个未迁；其中「占位符 UI 视图模板」这一必备资产确实缺失于本仓，但并非迁移遗漏，而是从未进入迁移范围。**

| # | 核验项 | 实测 |
|---|---|---|
| 1 | 源目录全树文件 | **38**（根层 19 ＋ docs 5 ＋ memory 10 ＋ `_quarantine` 1 ＋ 本轮治理三件套 3） |
| 2 | 已迁入本仓 | **20**（字节比对 `CMP_OK=15 / CMP_DIFF=5`；5 处差异均为目标侧 P2/P3 有意修改，见 `_MIGRATION-MANIFEST.md`） |
| 3 | 未迁入 | **18**＝10 份会话记忆 ＋ 3 份源端治理文件 ＋ 初始化方案 ＋ 4 篇外部参考（均属会话专属或委托指针未迁，非必备缺口） |

**关键缺口：4 个占位符渲染体系资产，源目录与本仓都没有**

| 资产 | 位置 | 源目录 | 本仓 |
|---|---|---|---|
| `template.html`（37 活占位符真模板） | `~/.workbuddy/skills/foggy-requirement-disambiguator/` | ✗ | ✗ |
| `render.py`（渲染器） | 同上 | ✗ | ✗ |
| `variables-example.json`（变量数据示例） | 同上 `examples/` | ✗ | ✗ |
| `gficp-render-example.html`（渲染示例） | 同上 `examples/` | ✗ | ✗ |

> 依据 07-14 记忆「示例文件归位 skill 目录」：`variables-test.json` / `gficp-render-test.html` 已从工作区移入 Skill 目录并更名，工作区不留重复副本。因此 P0 迁移时这 4 件**本就不在源目录**，不属于「19 项迁移清单」的遗漏；但若要在本仓重建可运行的 PC 端视图，它们是必备件。**是否迁入属决策项 6（引擎真值源迁仓）范畴，须另立 ADR，本文不预设。**

### 1.7 「九宫格前 UI 简化压缩」记忆核验（2026-11-10 二次订正）

**结论：记忆成立，但压缩对象是「诊断区文本形态」，不是 DOM 元素结构。** 上一版本节只测了 H1/H3/div 数量，据此否定压缩属**测错层**，本条撤销。用户给出的两段示例均在实体文件中逐字命中。

| 形态 | 实体载体 | 诊断区长度 | 特征 |
|---|---|---|---|
| **简化压缩版** | `gficp-v4-reflection-test.html`（07-06 19:22，V4 反思驱动版） | **347 字** | 单行紧凑：`5W1H补全：谁→个人自用 \| 什么→周报生成器 \| …`、`锚点（离散度低→单锚点）：…`、`量化：目标(4) 信息(5)…→平均4.2→9格(3×3)`；无 Markdown 标题 / 表格 |
| **未压缩版** | `gficp-dashiju-requirement.html`（07-15 15:49，最后版本） | **734 字** | 完整 Markdown：`## 区块 1：输入诊断与发散基底` + `### 5W1H 补全` + `\| 要素 \| 补全内容 \| 依据 / 默认 \|` 表格 + `### 锚点` / `### 领域路由` / `### 模糊评分` / `### 维度标签` |

**逐版诊断区文本量（实测）**：335 → 309（06-30）→ 730（07-06 V3，多锚点清单）→ **347（07-06 V4，压缩）** → **120（07-14 block5，进一步压缩）** → **734（07-15 最后版本，回退为完整展开）**。

- **压缩不是单调演进，而是「展开 → 压缩 → 再展开」**：V4 与 block5 是压缩态（V4 347 字、block5 仅 120 字），最后版本 `dashiju` 又回到完整 Markdown 表格。故「**最新版本做了简化压缩**」这一半不成立；成立的是「**中间某几版（V4 / block5）做过压缩**」。
- **两份文件的区块差异（与用户描述一致）**：`block5-test.html` 含 `⚠️ 潜在混沌模糊错误清单及修正建议`（区块 5）；`v4-reflection-test.html` 不含。诊断区 H3 标题亦不同：V4 用「🔍 输入诊断与发散基底」，block5 / dashiju 用「🔍 输入诊断与模糊量化」。
- **DOM 结构层面确实未变**：6 份 HTML 均为 H1×1、H3×1、4 个 div（`meta` / `fuzzy-badge` / `diagnosis-section` / `diagnosis-box`），元素集合与层级逐版相同。即**容器未简化，容器内文本被压缩**。（第 7 个文件 `gficp-dashiju-vars.json` 为 JSON 数据模型，无 DOM，不计入本结论。）

**记忆文件如何记载这段演进（第 5 问）**：记忆**没有**记载「诊断区简化压缩」这件事，只记载了引擎与区块的版本演进：

| 记忆 | 原文要点 |
|---|---|
| `2026-07-06.md` | 标题「SKILL.md 全面升级 (V3)」；7 处结构性修改，其中第 2 条「Step 0-1 输出 → **5W1H 显式补全表**：逐项标注 Who/What/When/Where/Why/How 状态」；`template.html` 移除 A1 默认标签与 `.default-badge` 样式。**未提压缩，且方向相反（显式补全表＝展开）** |
| `2026-07-14.md` | 开头「从 SKILL.md（**V4 反思驱动版**）+ `gficp-v4-reflection-test.html` 中反向抽象出三层认知结构」；「落地改动（**V4→V5**）」＝新增区块 5（误读风险清单）、`template.html` 增 `.risk-section` 与 `{{RISK_TITLE}}` / `{{RISK_TEXT}}`；「实测：`fill_gficp.py` 用真实模板+示例输入生成 `gficp-block5-test.html`」 |
| `2026-07-15.md` | 「GFICP 结构化：…产出诊断卡(5W1H/锚点/模糊评分/维度标签) + 九宫格…，渲染 `gficp-dashiju-requirement.html`；区块 5 误读风险清单化」 |

> **判定**：记忆记载的是 **V3 → V4（反思驱动）→ V5（区块 5）→ 07-15 实例化渲染** 这条「引擎能力 / 区块数」演进线；「诊断区文本从完整 Markdown 压缩为单行、再由最后版本展开」属于**渲染产物的呈现粒度变化**，未被记忆显式记录。因此你「记忆不一定准确」的提示成立——**不是记忆错了，而是记忆里没有这一层**；压缩事实只能从 HTML 产物本身取证。

### 1.8 退役边界重构：换芯不是全弃（2026-11-10 订正；v0.7.0 再修订）

**撤销上一轮「Skill 本体 6 件全属旧实现、整体退役」的判定。** 该判定把可复用的通用机制连同旧身份一起划入退役对象，属一刀切。用户主张成立：**新版＝新版占位符数据模型 ＋ UI 视图 ＋ 旧九宫格实例中的可复用部分（如渲染器）**。
>
> **v0.7.0 修订（D-C②，破坏性）**：v0.6.0 的「旧 `template.html` 改造复用」改为 **UI 视图新写模板**；旧 `template.html` 与 6 份硬编码 HTML 一律定位为「UI 视图模板规划与实现参考」（既非模板基线、亦非废品、不进运行时链路）。旧 `SKILL.md` 流程仍改写复用，`render.py` 通用机制仍复用。唯一真源见 §1.9；落点决策见 `ADR-002`。

#### 1.8.1 `render.py` 可复用边界（实测）

| 层 | 内容 | 判定 |
|---|---|---|
| **通用机制（可复用）** | stdlib-only 零依赖；`--data` / `--template` / `--output` / `--schema` CLI；stdin 输入；`{{KEY}}` 字符串替换；关键占位符漏填告警；模板残留占位符扫描；输出目录自动创建 | **复用**，与 GFICP 无耦合 |
| **契约相关（换版）** | 旧 `SCHEMA` 38 键常量表；`GRID_SIZE_CLASS` 9/12 → `COL_4_VISIBLE` 显隐逻辑 | **换版为 `pc-ui/1.0`**：32 键由规格文件读取（渲染器不内嵌常量表）；显隐改由 CSS class 驱动（`pc-ui-contract.md` §五）；新增纯文本 `html.escape` 与 `GUIDE_TABLE` 白名单拦截 |

> 结论：`render.py` 是**机制壳 + 契约芯**。四项通用机制复用；契约部分按 `pc-ui/1.0` 换版。**v0.8.0 修订**：v0.7.0 曾判「SCHEMA 与显隐规则整体替换」，该结论在「12 键自建夹具契约」语境下成立，但按 ben 后续「以仓内 PC UI 为基准逆向提炼」发令，基准 UI 明确保留 9/12 显隐，故现行口径改为**显隐保留**；旧 `render.py` 已全量归档，非「留用改造」。

#### 1.8.2 旧资产逐件裁定（7 行；不再一刀切）

| 资产 | 层 | 处置（v0.8.0 现行） |
|---|---|---|
| `SKILL.md` | 流程契约 + 装载身份 | **全量归档**；新版按基准逆向重写（D6 留壳换芯：身份名沿用，文件全新） |
| **`render.py`** | **通用渲染机制** | 四项机制由新版复用；旧文件**全量归档**，作溯源与回滚依据 |
| `template.html` | 旧 UI 视图（5 区块 + 主题 + copyCell） | **全量归档**；新版按基准重建 38 活占位符模板 |
| `examples/variables-example.json` | 旧 27 键契约样本 | **全量归档**；现行契约＝`docs/design/pc-ui-contract.md`（`pc-ui/1.0`） |
| `examples/gficp-render-example.html` | 旧模板渲染产物快照 | **溯源保留**（`copy_keep_original`），不作新版基线 |
| `references/gficp-engine-refined.md` | 历史引擎 prompt（A1 占格旧规则） | 已在本仓 `_archive/20260630-engine-history/` 留档 |
| 6 份硬编码 HTML 成品页（＋1 份 30 键变量 JSON） | 旧模板渲染产物 / 数据模型 | **「UI 视图模板规划与实现参考」**：既非模板基线，亦非废品；供**新写模板**规划与实现时对照（唯一真源见 §1.9），不进运行时链路 |

#### 1.8.3 真正待裁定的问题：新版是否沿用 `foggy-requirement-disambiguator` 技能身份

**不是「留壳还是退役」，而是「身份沿用与否」**；两条路 `render.py` 都必须保留。

| | **路线 1 · 留壳换芯**（沿用身份） | **路线 2 · 退壳换芯**（不沿用身份） |
|---|---|---|
| `SKILL.md` | **保留并改写**：换新占位符数据模型、新流程、新兜底；保留 name / trigger / 装载契约 | 旧身份退役；另立新技能 SKILL.md |
| `render.py` | **留用原文件**，替换 `SCHEMA` 38 键 | **迁移到新技能**（或共享位），替换 schema；旧位仅留兼容指针 |
| 新 UI 模板 | **新写**并留用 | **新写**并落新技能目录 |
| 旧 `template.html` | 降为规划参考，留原位 | 降为规划参考，旧位随身份退役 |
| 旧流程 | 改写后留用 | 改写后迁移到新技能 |
| 旧 38 键 examples | 退役，随旧契约 | 退役，随旧契约 |
| 旧技能身份 | 保留，可继续 `@skill:` 调用 | 退出扫描根（`gen-index` 不再计入）；**`SKILL.md` 保留原地作兼容指针**，防悬空引用 |
| 指针处置 | **无需改指**（目标未变），按台账标注契约已换版 | **统一改指新落点**，同步 K2 索引与链接校验 |
| 适用 | 新版仍是平台 Agent 语境的可装载 Skill | 新版是独立技能身份（形态① 仍为 Skill） |

> **指针口径订正**：原表称「仓内 7 处指针」，实测口径不可对账。全量枚举见 `docs/design/asset-pointer-inventory.md`：**含路径字面 12 处**（A 类现行指针 6 处／B 类史实 5 处／C 类归档存量 1 处）＋ D 类身份提及若干。D6 裁定前 MUST NOT 提前改指；裁定后按台账 A 类 6 处执行。

**平台既有范式佐证（路线 2 可复用）**：`_archive/20261101-retired-clarify-family/README.md` 记载「已物理退役 → 内核已迁入共享位」——确定性内核按三形态处置规（`module` ＋ `copy_keep_original`）迁入 `_shared/converge/`，消费方指针改指新工序，旧件降为溯源与回滚依据，`git mv` 保留 rename 历史，配观察期与回滚口径。该先例实测含 `改指` / `退出扫描根` / `登记键保留` / `观察期` / `copy_keep_original` 五项机制，**证明「身份退役 ≠ 实现全弃」**；共享位 `_shared/converge/render/scripts/render.py` 已有同类渲染器落点。

#### 1.8.4 执行前提（v0.8.0 更新）

- **运行时资产已落盘**：`~/.workbuddy/skills/foggy-requirement-disambiguator/` 8 件（D6 留壳换芯已裁定、原位重建）；旧版 6 件全量归档 `_archive/20261110-gficp-grid-retired/`。`engine/` 仍只持指针。A 类 6 处指针已按「契约换版」标注、0 处改指。
- **仓内验收已跑通**：`tests/verify_pc_ui.py` 轨道 R 5 项 FAIL 全定性、轨道 U 7/7 PASS（RC=0）；产物锚 `tests/evidence/pc-ui-a.html` / `pc-ui-b.html`。旧 `pc-grid/1.0` 的 19 项断言与 golden 已归档，**不再作为现行证据**。
- **旧版可回滚**：归档 6 原件实测 61,302 B，回滚三步 + dry-run 见归档 `_MANIFEST.md` §三；MUST NOT 直接覆盖或删除任一版本。
- 路线 2（退壳换芯）如将来启用，须另立 ADR，含归档方式 / 兼容指针 / 观察期 / 回滚口径四项（对齐平台先例）。

### 1.9 四层解耦与实例化形态（**本文唯一真源**）

> **SSOT 声明（v0.8.0）**：四层解耦、两形态优先级、方案 A 及其判据**只在本文定义**；结论前置、§1.5、§1.8、§十、D6、`docs/INDEX.md` 与工作日志中的相关表述一律是指针或修订记录，MUST NOT 另立第二份完整表述。落点与换版决策见 `ADR-002` §五，契约字段唯一真值源见 `docs/design/pc-ui-contract.md`，验收与证据见 `tests/INDEX.md`。

**结论：调整思路不是推翻重来，而是「四层解耦 ＋ 复用渲染器机制壳」；采纳方案 A。**

#### 1.9.1 新版实例化形态与优先级

| 形态 | 产物 | 数据契约 | 状态 |
|---|---|---|---|
| **① Skill** | **PC 端网页模板** | **`pc-ui/1.0`**（唯一规格真值源 `docs/design/pc-ui-contract.md`） | **P1**；D6 留壳换芯已裁定，Skill 8 件已落盘，A1–A7 轨道 U 7/7 PASS |
| **② 小程序** | 本规范定义的九宫格界面 | `gfig-ui/2.0`（本文 §二） | **P2**；规格草稿，D1/D2/D3 待裁定，不进入实现 |

- **D-B②：撤销串行定稿**。v0.6.0 的「① 完成 Skill 替代后才推进 ②」是**资源聚焦约束，非技术依赖**：两形态契约显式隔离、UI 形态不同、② 用 `normalize()` + swiper 不消费 `render.py`。改为 **P1/P2 优先级**后，② 的启动不再绑定 ① 完成；P2 表示优先级，**不代表放行实现**。决策依据见 `ADR-002` §二 D3。
- **MUST NOT 混用两套数据模型**：PC 端 `pc-ui/1.0`、小程序端 `gfig-ui/2.0`。两者共享 `schema_version` 协议保留字但取值不同；字段集、数据形状、交互与运行时均不同，MUST NOT 互相映射。`pc-grid/1.0` 已标 `superseded` 并归档，**不是第三套现行契约**。
- 本规范属形态 ②，当前阶段为**规格草稿**，MUST NOT 因形态 ① 推进而提前进入实现；§二 契约不因形态 ① 改动。

#### 1.9.2 四层解耦（方案 A）

| 层 | 职责 | 新版形态 ① 的做法（v0.8.0） | 旧资产处置 |
|---|---|---|---|
| **数据模型** | 定义占位符契约 | **`pc-ui/1.0`**：32 键（M-09 由 38 键裁剪第 4 列）、`schema_version` 值域隔离、单向派生（规格 → 技能 `contract.json`） | `pc-grid/1.0` 12 键契约**已归档标 superseded**，不作现行依据 |
| **UI 视图模板** | **非硬编码**，保留 `{{占位符}}`，只放结构、不放成品内容 | **按基准重建**：38 个活占位符、五区块（基准 h3 实测顺序）、9/12 格 DOM、复制与标题提取交互 | 6 份硬编码 HTML 为**结构逆向来源 / 规划与实现参考**，不进运行时链路；旧 `template.html` 已归档 |
| **渲染器** | 占位符替换、输出 HTML | 复用四项通用机制；`SCHEMA` 由契约读取不内嵌；**显隐规则按基准保留**；纯文本 `html.escape` + `GUIDE_TABLE` 白名单危险标签拦截 | 旧 `render.py` 已全量归档，作溯源与回滚依据 |
| **流程** | 输入 → 数据 → 渲染 → 产物 | `SKILL.md` 按基准逆向重写 Step 0–3 + 五区块，含双语境红线与渲染产物护栏 | 旧流程归档，不复用 |

> **硬编码 HTML 的准确定位**：「**UI 视图模板规划与实现参考**」——既不是模板基线（改数据不改变页面），也不是废品（承载九宫格结构、诊断区、区块演进的可核事实）。方案 A 下只作规划与实现阶段的对照物，不进入运行时链路。

#### 1.9.3 方案对比与采纳

| 方案 | 做法 | 评估维度：解耦 / 成本 / 旧键残留风险 / 可验证性 | 判定 |
|---|---|---|---|
| **A（采纳）** | 契约 / 模板 / 渲染器 / 流程四层分离；复用渲染器机制壳；**新写模板**；硬编码页作规划参考 | 解耦高／成本中／残留低／可跑垂直切片 | **采纳**：换 UI 只改模板，换契约只改数据模型层 |
| B（最小改造） | 只改旧 `template.html`，`render.py` 不动，`SKILL.md` 改写 | 解耦低／成本低／残留**未实证** | **风险登记（非实证否决）**：v0.6.0 写「仍可能耦合」属可能性推断；可证伪依据应为「`render.py --schema` 仍输出 38 键 → A3 必失败」。因成本优势不足以抵消该确定性风险，不选 |
| C（不调整） | 继续硬编码成品页 | 解耦无／成本低／残留高／不可验证 | **有实证否决**：§1.1.1 实测 6 份 HTML 活占位符 0、改 JSON 不改变页面 |
| D（v0.7.0 补列） | 复用机制壳 + 契约另立，但**改造**旧模板 | 解耦中／成本中／残留中 | 曾被 A 的「改造复用」隐含覆盖；D-C② 后明确为**独立候选并否决**：去 5 区块＋按九宫格重写实质近重写，改造净收益低且把 ① 绑在 D6 |

**采纳 A 的核心理由**：四层解耦后「换 UI」只改模板层、「换契约」只改数据模型层、机制壳不动；这一结论**不由文本断言证明，而由实跑证明**——`tests/verify_pc_ui.py` 的 U4 实跑显示：两份仅差 `C_B1` 的数据渲染出 7944/7918 字符（9963/9885 字节）不同 HTML，且差异只落在该占位符位；产物锚 `tests/evidence/pc-ui-a.html` / `pc-ui-b.html`。**边界**：方案 A 解决的是**新链路**的数据可变性；6 份已固化产物不在运行时链路内，A6 只负责其登记，不声称使其可变。

#### 1.9.4 方案 A 的完成判据（形态 ① · v0.8.0 修订）

> **判据换版说明**：v0.7.0 的 A1–A7 基于自建 12 键测试夹具契约 `pc-grid/1.0`。ben 后续发令「以仓内 PC UI 为基准逆向提炼、硬删旧 Skill、新建 Skill」，该契约已归档标 `superseded`。本节按 `ADR-002` §五补充条款修订为 **`pc-ui/1.0` 判据**；原判据对新 Skill 的实跑结果（含 FAIL 项与定性）见 `tests/evidence-a1-a7.md` 轨道 R，**A2/A3/A5 未标已完成**。

| # | 判据（v0.8.0 现行） | 验证方式 | 仓内断言 |
|---|---|---|---|
| A1 | 唯一 `schema_version = pc-ui/1.0`；规格真值源 `docs/design/pc-ui-contract.md` 独立成文；技能 `contract.json` 单向派生（键集合 38、无重复、与规格逐键一致） | 规格↔契约逐键比对 + `truth_source` 声明检查 | `tests/verify_pc_ui.py` U1 |
| A2 | 新模板为**非硬编码**：活占位符集合 == 契约 32 键、无成品内容；五区块结构按基准 h3 实测顺序 | 模板扫描 + 与 6 份硬编码 HTML 成品文本比对零命中 | U2 / U5 |
| A3 | 机制壳保留四项通用机制；`--schema` 与契约逐键一致；显隐规则**按基准保留**（`GRID_SIZE_CLASS` → `COL_4_VISIBLE`） | 实跑 `--schema` + 源码检索 | U3 |
| A4 | **同一模板换数据 → 输出随之改变**，且差异仅落被改占位符位 | 两份数据实跑 + 差分定位，产物锚 `tests/evidence/pc-ui-a.html` / `pc-ui-b.html` | U4 |
| A4′ | 同一数据换模板 → 输出随之改变 | 双模板 A/B 测试（变体模板 `tests/templates/pc-ui-variant.html`；产物锚 `tests/evidence/pc-ui-a-variant.html`） | **PASS**（U11，2026-11-23 复跑：变体模板 11210 字 vs 基准 13192，输出不同、残留占位符 ∅） |
| A5 | 流程文件指向 `pc-ui/1.0` 与新模板；五区块顺序与基准一致；对 3 个仓外消费方完成语义比对 | 全文检索 + `tests/evidence-pointer-audit.md` | U5 / 语义比对表 |
| A6 | 6 份硬编码 HTML 为「结构逆向来源 / 规划与实现参考」，**不进运行时链路** | 渲染器源码无 fixtures 读取；规格显式声明 | U6 |
| A7 | 残留占位符 = 0；纯文本字段 5 类危险字符全转义；`GUIDE_TABLE` 白名单拦截危险标签；漏填告警可触发；输出确定性 | 实跑（细则见 `pc-ui-contract.md` §六 / §七） | U7 |

> **状态（v0.8.0）**：`tests/verify_pc_ui.py` 双轨实跑——轨道 R（原 v0.7.0 判据）**5 项 FAIL，全部定性「判据需修订」，A2/A3/A5 未标已完成**；轨道 U（现行判据）**8/8 PASS，RC=0**。Skill 8 件已落盘并通过自检，A4′ 仍待补。MUST NOT 把 Skill 自带 `verify.py` 的 12/12 当作仓内 A1–A7 验收结论。
>
> **状态订正（2026-11-23，TD-03 收口）**：复跑 `tests/verify_pc_ui.py`，轨道 U **U1–U14 全 PASS，RC=0**；A4′（U11）已 PASS（证据见上表 A4′ 行）。轨道 R 5 项 FAIL 仍为「判据需修订」定性留痕，不参与 RC。上句 v0.8.0「8/8、A4′ 待补」为当时状态，保留不回改。

## 二、数据格式（唯一事实源）

### 2.1 字段契约 `gfig-ui/2.0`

| 字段 | 类型 | 约束 |
|---|---|---|
| `schema_version` | string | 固定 `gfig-ui/2.0` |
| `raw_input` | string | 用户原始模糊输入全文（仅作上下文，不单独展示） |
| `generated_at` | string | ISO 8601（日期时间国际标准格式） |
| `grid.primary_count` | int | 主结果数，取值域 **{2, 3, 4}**（v2.0.0 9±3 弹性；默认 3）；MUST 由数据驱动，前端 MUST NOT 硬编码 |
| `grid.slots` | string[] | 横向位序，固定 `["left_alt", "primary", "right_alt"]`；长度 3 |
| `cells[]` | object[] | 长度 = `primary_count × 3`（即 6／9／12）；每主结果 1 主位 + 2 备位，MUST 全覆盖、不得缺格 |
| `cells[].id` | string | `P{p}-{slot}`，如 `P1-primary` / `P1-left_alt`，全局唯一 |
| `cells[].primary_index` | int | 0 起算，0..`primary_count-1` |
| `cells[].slot` | enum | `left_alt` / `primary` / `right_alt` |
| `cells[].slot_index` | int | 0 / 1 / 2，对应 `grid.slots` 下标；**默认游标＝1（主结果）** |
| `cells[].is_primary` | boolean | `slot === "primary"` 为 true（3 张）；其余 6 张为备选 |
| `cells[].label` | string | 卡片内位置标签，如 `P1 · 主结果` / `P1 · 备选左` |
| `cells[].full_input` | string | **机制流程的真实处理结果**——由 M6→M7 生成链路产出的成品（可执行提示词／文本修改结果／疑问清单等，随输入语义而定）；MUST NOT 为「原始输入＋旁注文字描述」的拼接，MUST NOT 为摘要、关键词、截断文本或占位符（v2.0.0 订正，废止 `provider.js` 原「原始输入：…本条为完整文本…」拼接式） |
| `cells[].content_kind` | enum | 固定 `full_input`；预留扩展，不预设其他值 |

**与 PC 端切断（MUST NOT）**：本契约 MUST NOT 出现或映射下列两套字段——① **当前项目 PC 端基线** `gficp-dashiju-vars.json` 的 30 键；② **旧版 Skill（准备弃用）** `render.py --schema` 的 38 键。具体含 `RAW_INPUT`、`DIAGNOSIS_TEXT`、`FUZZY_LEVEL`、`FUZZY_CLASS`、`ROW_*`、`COL_*`、`C_*`、`GUIDE_TABLE`、`FALLBACK_*`、`RISK_*`、`DEFAULT_CELL` 等。MUST NOT 承载输入诊断、决策建议、兜底自答、误读风险清单、模糊度徽章等九宫格之外的功能。**小程序端只消费 9 张卡片本身；两套 PC 数据模型均非本契约真值源（见 §1.5）。**

> **作用域限定（v0.7.0 补 U8；v0.8.0 换版）**：**此禁用仅对形态 ②（小程序）成立**。形态 ①（PC 端 Skill）按 §1.9 使用独立的 **`pc-ui/1.0`** 契约（`docs/design/pc-ui-contract.md`），**不在此限**；6 份硬编码 HTML 在形态 ① 中定位为「结构逆向来源 / 规划与实现参考」。本段标题「与 PC 端切断」指**契约层隔离**，MUST NOT 被读作「PC 端资产一律不得复用」。两契约共享 `schema_version` 保留字但取值不同，隔离判据见 `pc-ui-contract.md` §八。

### 2.2 完整样例

```json
{
  "schema_version": "gfig-ui/2.0",
  "raw_input": "帮我做个高效的用户系统",
  "generated_at": "2026-11-10T01:15:00+08:00",
  "grid": { "primary_count": 3, "slots": ["left_alt", "primary", "right_alt"] },
  "cells": [
    {
      "id": "P1-primary", "primary_index": 0, "slot": "primary", "slot_index": 1,
      "is_primary": true, "label": "P1 · 主结果", "content_kind": "full_input",
      "full_input": "帮我做个高效的用户系统。目标是从零搭建一套账号与权限体系，需覆盖注册、登录、角色授权与审计日志；请给出可直接执行的完整方案，包含数据表设计、接口清单与实施顺序。"
    },
    {
      "id": "P1-left_alt", "primary_index": 0, "slot": "left_alt", "slot_index": 0,
      "is_primary": false, "label": "P1 · 备选左", "content_kind": "full_input",
      "full_input": "帮我做个高效的用户系统。重点在响应速度，要求首屏与登录接口 P95 低于 200ms；请给出以缓存与轻量账号模型为核心的完整实施方案，包含压测口径与回退路径。"
    },
    {
      "id": "P1-right_alt", "primary_index": 0, "slot": "right_alt", "slot_index": 2,
      "is_primary": false, "label": "P1 · 备选右", "content_kind": "full_input",
      "full_input": "帮我做个高效的用户系统。重点在多租户隔离与合规审计，请给出以租户维度拆分权限模型与操作留痕的完整实施方案，含数据边界说明与验收口径。"
    }
  ]
}
```

> 样例仅列 P1 的 3 张卡示意结构；**真实数据 MUST 填满 3 主 × 3 位 = 9 张卡**（3 张主结果 + 6 张备选）。

### 2.3 不变量（Invariants）

① 每张卡 MUST 含非空 `full_input`；② 复制 MUST 逐字使用 `full_input`；③ 界面 MUST NOT 截断、摘要或省略 `full_input`，须展示全文（对应「每一格都是完整原始输入，不是摘要或关键词」）；④ 卡片 MUST 显式标注「完整原文」；⑤ 每主结果 MUST 恰有 1 主位 + 2 备位；⑥ 数据出口 MUST 传完整 cell 对象，MUST NOT 降级为 id 或摘要。

## 三、页面布局（结构，非视觉）

```
┌──────────────────────────────────┐
│  九宫格卡片（占满全屏，唯一可见 UI）  │
│  ┌ 卡内顶部 · 位置指示 ─────────┐  │  P1 · 主结果 ／ ○ ● ○（左备·主·右备）
│  │                            │  │
│  │  完整原文  full_input        │  │  scroll-view 可纵向滚动，不得截断
│  │  （全文）                    │  │
│  │                            │  │
│  ├ 卡片底部 ───────────────────┤  │
│  │      [ 复制当前内容 ]         │  │  唯一按钮；无「下一步」
│  └────────────────────────────┘  │
└──────────────────────────────────┘
   手势层（不可见容器，仅捕获手势）
   上下滑 → 切 primary_index（3 主结果）
   左右滑 → 切 slot_index（左备 / 主 / 右备）
```

- **无独立轴区、无独立操作区、无九宫格之外的任何可见界面**；位置指示与复制按钮均为卡片内部元素。
- **v1.0.0 界面形态订正（2026-11-19）**：上句「无九宫格之外的任何可见界面」限定于**结果呈现**；自本版起新增两个界面，均不引入新功能域：① **单卡结果视图**——一次只渲染 1 张卡（承载 `full_input`），九格缩略导航条显示 `cells.length` 项、当前高亮；手势轴向裁决仍按 §五，导航条为可见但只读的位置指示。② **独立输入视图**——新页面，含需求输入框（500 字上限+计数）、档位选择器、生成按钮，四态＝输入／生成中／结果／错误；复用 M5→M6→M7→M3，不改契约。历史正文保留不回改；现行组件表见 §四 v1.0.0 增补行。
- 手势层是不可见容器，**不构成 UI**；卡片区 MUST `catchtouchmove` 隔断非手势元素的冒泡。
- 主内容区 MUST 占满剩余高度且内部可纵向滚动（全文可能超屏）；**纵向滚动与上下切换主结果 MUST 由 §五 方向锁定裁决，不得同时响应**。
- 视觉样式（颜色、字号、圆角、阴影）自 v1.0.0 纳入本文范围；**视觉 token 真源见 §4.1**（L3-2 订正：原「见 §10 视觉 token」为本文件自指错误——本文件 §10 是修订记录，无 token；plan §10 亦只持指针）。

## 四、组件规范

| 组件 | 职责 | 关键约束 |
|---|---|---|
| `grid-card` | 唯一可见组件：位置指示 + 完整原文 + 复制按钮 | 一次只渲染 1 张卡；MUST NOT 渲染 5 区块或任何诊断信息 |
| `slot-indicator` | 卡内顶部：`P{p}` 与左备 / 主 / 右备 三点指示 | 只读；MUST 由 `primaryIndex` / `slotIndex` 派生，不持有独立状态 |
| `full-text` | 渲染 `full_input` 全文 | `user-select` 可选中；MUST NOT 截断或省略号 |
| `copy-button` | 卡片底部**唯一按钮**，复制当前卡全文 | 调 `wx.setClipboardData({ data: currentCell().full_input })`，MUST 逐字一致 |
| `gesture-layer` | 不可见容器，唯一手势捕获入口 | 绑定 `bindtouchstart/move/end`；无可见 UI |

**已删除组件**：`axis-bar`（独立轴区）、`cell-view`（独立格视图）、`next-button`（下一步）——后者的按钮与事件均属悬空冗余，MUST NOT 重新引入。

### 4.1 v1.0.0 组件与视觉增补（2026-11-19，ben 裁定 C1 回写规格）

> 本节是 §四 现役增补，与上表并存；上表历史行不回改，冲突处以本节为准。

| 组件 | 职责 | 关键约束 |
|---|---|---|
| `single-card-view` | 单卡结果视图：一次只渲染 1 张卡 | 承载 `full_input`；卡头显式「完整原文」＋位置；底部唯一复制按钮，MUST NOT 加「下一步」 |
| `card-nav-strip` | 分层联动导航条，**可点选的位置指示**（v2.0.0 订正） | 项数 MUST ＝ `cells.length`（6/9/12 随档位）；**导航条 MUST NOT 带任何文字**，仅以位置点/色块表达（原 `{{nav.label}}` 撤销）；分层联动＝当前卡对应的导航点高亮、同一 `primary_index` 组内其余点按左右距离灰度递减、跨组点低灰度；左右切换（slotIndex 变更）同步高亮同组内的点；点击＝可选取址（写入 `primaryIndex`／`slotIndex`），MUST NOT 在组件内持有第二份游标。**同层复用**：切换到任意主结果（A2／B2／C2…）时复用同一组三条导航点（左备/主/右备），不为每组另建视觉结构（L3-3 订正保留：原「只读」与「点击」并述矛盾已消） |
| `card-label-bar` | 卡片标签栏（v2.0.0 新增） | **右侧**为主备内容标识＋`{{纵横轴依据}}`（即该卡在 3 主×3 位中的主/备与轴向定位）；**中部**放该卡片 `{{主题}}`——空间充足则居中、不足则左置；**居中或左置必须在设计阶段一次性定死并写入本规格，运行时 MUST NOT 动态切换**。现行裁定：**固定左置**（窄屏一致性优先，避免长主题在居中时挤压右侧主备标识） |
| `input-view` | 独立输入页 | 多行输入（**10000 字**上限＋计数，超限截断并提示；原 500 字口径作废）；**无档位控件**——N 由 engine 五维评估弹性决定（v3；原「档位三选」条款作废，见本节 v3 组件订正 `input-view` 条）；生成按钮；四态＝输入／生成中／结果／错误；错误态保留输入不渲染半成品；**生成成功后 MUST 自动跳转结果页**（v2.0.0 新增，见 REQ-14），撤销原「生成后点链接」二段式 |
| `chat-view` | 独立 AI 会话页（v2.0.0 纳入功能域真源） | 九宫格功能域之外的**唯一白名单例外**：多轮对话输入/发送/清空，云函数 `chat` 通道；按钮职责＝「发送消息」（请求 AI 回复），与 `input-view` 的「生成九宫格」（本地/API 机制流程产出 9±3 卡）职责正交，MUST NOT 混称；禁止在会话页内嵌九宫格生成/复制能力 |

**v3 组件订正（2026-11-20，ben 发令；覆盖上表 v2.0.0 相应条款）**：
- `card-nav-strip`：**恒为 3 条**（当前主结果组的左/主/右位），不是 `cells.length` 条；切到 A2/B2/C2 复用同 3 条结构；当前点亮、两端灰度；无文字。
- `card-label-bar`：中部主题**固定左置**（沿用 v2 裁定）；右侧主备内容＋**纵横轴依据**（如"行=目标维度/列=稳妥"），MUST NOT 为固定"主/备结果"字样。
- `single-card-view`：`full_input` 为**纯净最终处理结果**（可复制区），MUST NOT 含流程标签/主题/处理过程描述；关键信息（主题、轴依据）提炼到标签栏（非复制区）；复制区**可编辑**（textarea，编辑即回填）。
- `input-view`：档位三选控件**撤销**（v2 条款作废），N 由 engine 五维评估机制弹性决定；字数上限 **10000**（原 500 作废），超限提示并截断；发送/生成按钮**置于输入框内右置**，输入框随键盘弹起、随内容弹性伸缩（非固定高度）。

**档位定义域（v2.0.0 订正 · 9±3 弹性，废止原固定 3/D12）**：`gfig-ui/2.0` 的主结果数 MUST ＝ `grid.primary_count`，**现行取值为 2／3／4 三档**（对应 6／9／12 卡），卡片数 ＝ `primary_count × 3`。用户诉求原文「9±3 弹性卡片」即 9 卡基准上下浮动一档＝6／9／12；**注意这与 PC 形态① `GRID_SIZE_CLASS` 的 `6/9/12` 是不同实体**——小程序侧以 `primary_count`（主结果数 2/3/4）表达，PC 侧以 `GRID_SIZE_CLASS`（格数 6/9/12）表达，两者数值巧合相同但语义不同，禁止互相映射实现（不得把 PC 的 size 字符串直接当 primary_count）。**废止记录**：原 L376「现行固定 3／`primary_count≠3` 必须被拒」及 plan C2/D12「传 6 产 18 卡可过检已闭」的固定档裁决，自 v2.0.0 起作废（ben 2026-11-20 发令订正）；~~输入页档位由静态标签改为**显式三档选择**（6/9/12 卡，对应 primary_count 2/3/4），默认 9 卡~~（**v3 作废**：三选控件已撤销，N 由 engine 五维评估机制决定，见上文 v3 组件订正 `input-view` 条）；超出 {2,3,4} 的输入 MUST 被拒。

**视觉 token 真源（「是什么」唯一落点）**：颜色＝主色 `#185FA5`／正文 `#1F2329`／次文字 `#5F6368`／卡片底 `#F7F8FA`／边框 `#D9DCE1`／错误 `#B3261E`／成功 `#1A6B57`；字号 11/12/14/16/20px（行高 1.6，正文 ≥14）；圆角 12/8/16px；间距 4/8/12/16/24px；热区 ≥44×44pt。暗色映射：背景 `#12141A`／正文 `#E8EAED`／主色 `#7FB0E8`／次文字 `#9AA0A6`／错误 `#F2B8B5`／成功 `#7BD0BC`（后三色为 v1.0.0 补齐）。对比度分档：正文 ≥4.5:1、次文字 ≥4.5:1、语义色 ≥4.5:1；**实算（WCAG 相对亮度）**：亮色正文 `#1F2329` 对白底 **15.78:1**；暗色五色对 `#12141A` 依次＝正文 `#E8EAED` **15.27**／主色 `#7FB0E8` **8.13**／次文字 `#9AA0A6` **6.97**／错误 `#F2B8B5` **10.78**／成功 `#7BD0BC` **10.16**，均 ≥4.5:1（L3-4 订正：原「六色 12.6/6.97/10.78/10.16」与「亮色 15.6」误记，已按复算更正）。单位口径：设计值 px → 实现 rpx（750 基准）。

**状态单一源**：页面只持有 `primaries`（由 `cells` 归一化）、`primaryIndex`、`slotIndex`、`slots`。MUST NOT 在各组件内保存第二份游标。

## 五、手势冲突解决方案

### 5.1 主方案：单一手势裁决层 + 方向锁定（WebView / Skyline 均兼容）

**根因**：嵌套双层 swiper（外层 `vertical`、内层横向）在 WebView 渲染下会争抢同一触摸序列；微信官方 Skyline 手势文档亦指出纵向手势监听会阻断内部手势。

**裁决规则**：

1. 手势层统一捕获 `touchstart / touchmove / touchend`，为**整个卡片区唯一手势入口**。
2. `touchstart` 记录起点；首次位移超过阈值 `AXIS_LOCK_THRESHOLD`（建议 12 px）时**锁定主轴**：`|dy| ≥ |dx|` → `vertical`，否则 `horizontal`。
3. 锁定后**本次手势内轴向不可改判**，MUST NOT 再响应另一轴 —— 斜向滑动只触发一个方向，从机制上杜绝「手势互相打架」。
4. `touchend` 按锁定的轴与位移符号计算 `±1` 步，更新对应游标并**钳制**：`primaryIndex ∈ [0, primary_count-1]`、`slotIndex ∈ [0, 2]`；越界不循环、不回绕。
5. 切换 `primaryIndex`（上下滑）时 `slotIndex` MUST 归 **1**（回到该主结果本体）；切换 `slotIndex`（左右滑）不动 `primaryIndex`。
6. 两层 swiper 仅作**视觉容器与切换动画**，MUST 设 `disable-touch` 禁用用户拖动，由代码驱动 `current`。
7. `bindchange` 回调 MUST 检查 `event.detail.source`（官方提示：在 change 中 `setData` 改 `current` 会触发循环调用）。

### 5.2 备选方案：Skyline 手势协商（仅 Skyline 渲染）

用微信官方手势系统的 `should-response-on-move`（移动中是否响应）、`simultaneous-handlers`（并存手势节点）、`native-view`（代理原生节点，纵向滚动代理 `scroll-view`、横向代理 `swiper`）做协商。适用条件：Skyline 渲染 + 对应基础库版本。**主方案优先**，因不依赖渲染引擎版本。

### 5.3 官方依据

- [swiper 组件文档](https://developers.weixin.qq.com/miniprogram/dev/component/swiper.html)：`vertical`、`direction`（3.8.10）、`bind:transition`（`dx/dy`）、`disable-touch`、`bind:change` 的 `source` 字段与循环调用提示。
- [Skyline 手势系统](https://developers.weixin.qq.com/miniprogram/dev/framework/runtime/skyline/gesture.html)：`pan` 与 `vertical-drag` 的判定差异、纵向手势阻断内部监听、`should-response-on-move` / `native-view` 代理。

## 六、代码片段（规范骨架，非完整工程）

### 6.1 WXML（结构）

```xml
<view class="ui-root">
  <view class="ui-gesture"
        bindtouchstart="onTouchStart"
        bindtouchmove="onTouchMove"
        bindtouchend="onTouchEnd">
    <swiper vertical current="{{primaryIndex}}" disable-touch duration="180"
            bindchange="onPrimaryChange">
      <swiper-item wx:for="{{primaries}}" wx:key="id">
        <swiper current="{{slotIndex}}" disable-touch duration="180"
                bindchange="onSlotChange">
          <swiper-item wx:for="{{item.slots}}" wx:key="id">
            <view class="ui-card">
              <view class="ui-card__head">
                <text>{{item2.label}} · 完整原文</text>
                <text>P{{primaryIndex + 1}} ／ {{slotIndex === 0 ? '备选左' : slotIndex === 1 ? '主结果' : '备选右'}}</text>
              </view>
              <scroll-view scroll-y class="ui-card__body">
                <text user-select class="ui-card__text">{{item2.full_input}}</text>
              </scroll-view>
              <view class="ui-card__foot" catchtouchmove="noop">
                <button bindtap="onCopy">复制当前内容</button>
              </view>
            </view>
          </swiper-item>
        </swiper>
      </swiper-item>
    </swiper>
  </view>
</view>
```

### 6.2 JS（方向锁定 + 复制 + 纯数据出口）

```js
const AXIS_LOCK_THRESHOLD = 12; // 方向锁定阈值（px）
const MOVE_STEP_THRESHOLD = 12; // 触发一步切换的最小位移（px）
const PRIMARY_SLOT = 1;         // 主结果位：left_alt=0 / primary=1 / right_alt=2

function clamp(n, lo, hi) { return Math.max(lo, Math.min(hi, n)); }
function normalize(payload) {
  // 扁平 cells → primaries[].slots[3]；缺格 MUST 报错，不静默补齐
  const { primary_count, slots } = payload.grid;
  const out = [];
  for (let p = 0; p < primary_count; p++) {
    const row = [];
    slots.forEach((slot, v) => {
      const cell = payload.cells.find(c => c.primary_index === p && c.slot === slot);
      if (!cell || !cell.full_input) throw new Error('MISSING_FULL_INPUT P' + p + '-' + slot);
      if (cell.slot_index !== v) throw new Error('SLOT_INDEX_MISMATCH P' + p + '-' + slot);
      row.push(cell);
    });
    out.push({ id: 'P' + (p + 1), slots: row });
  }
  if (out.reduce((n, r) => n + r.slots.length, 0) !== primary_count * 3) {
    throw new Error('CARD_COUNT_MISMATCH');
  }
  return out;
}

// 数据出口契约（§七）：纯读取 + 注入点，当前不绑定任何 UI 事件、不主动调用
let selectionSink = null;
function registerSelectionSink(fn) { selectionSink = fn; }
function getCurrentSelection(ctx) { return ctx.currentCell(); } // 供未来接入方读取
function emitSelection(payload) {                              // 当前无调用方
  if (typeof selectionSink === 'function') selectionSink(payload);
}

Page({
  data: { primaries: [], primaryIndex: 0, slotIndex: PRIMARY_SLOT, primaryCount: 0 },
  _touch: null,

  onLoad() {
    const payload = require('./sample.js'); // 本地样例；云端就绪后替换为云函数返回，契约不变
    const primaries = normalize(payload);
    this.setData({ primaries, primaryIndex: 0, slotIndex: PRIMARY_SLOT,
                   primaryCount: payload.grid.primary_count });
  },

  currentCell() {
    return this.data.primaries[this.data.primaryIndex].slots[this.data.slotIndex];
  },

  onTouchStart(e) {
    this._touch = { x: e.touches[0].clientX, y: e.touches[0].clientY, axis: null, delta: 0 };
  },
  onTouchMove(e) {
    const t = this._touch;
    if (!t || t.axis) return; // 已锁轴，本次手势不再改判
    const dx = e.touches[0].clientX - t.x;
    const dy = e.touches[0].clientY - t.y;
    if (Math.abs(dx) < AXIS_LOCK_THRESHOLD && Math.abs(dy) < AXIS_LOCK_THRESHOLD) return;
    t.axis = Math.abs(dy) >= Math.abs(dx) ? 'vertical' : 'horizontal';
    t.delta = t.axis === 'vertical' ? -dy : -dx;
  },
  onTouchEnd() {
    const t = this._touch; this._touch = null;
    if (!t || !t.axis || Math.abs(t.delta) < MOVE_STEP_THRESHOLD) return;
    const step = t.delta > 0 ? 1 : -1;
    if (t.axis === 'vertical') {
      this.setData({
        primaryIndex: clamp(this.data.primaryIndex + step, 0, this.data.primaryCount - 1),
        slotIndex: PRIMARY_SLOT // 切主结果后回到该主结果本体
      });
    } else {
      this.setData({ slotIndex: clamp(this.data.slotIndex + step, 0, 2) });
    }
  },

  onPrimaryChange(e) { if (e.detail.source === 'touch') return; /* 代码驱动，勿回写 current */ },
  onSlotChange(e) { if (e.detail.source === 'touch') return; },

  onCopy() { wx.setClipboardData({ data: this.currentCell().full_input }); },

  noop() {},
  // 数据出口能力（可被未来执行层调用，当前不触发）
  getCurrentSelection, registerSelectionSink
});
```

### 6.3 WXSS（仅结构性约束，不含视觉样式）

```css
.ui-root { height: 100vh; }
.ui-gesture { height: 100%; }
.ui-card { height: 100%; display: flex; flex-direction: column; box-sizing: border-box; }
.ui-card__head, .ui-card__foot { flex: none; }
.ui-card__body { flex: 1; min-height: 0; }
.ui-card__text { display: block; word-break: break-all; }
```

## 七、数据出口契约（保留可接入能力，不绑定 UI）

| 项 | 定义 |
|---|---|
| 读取出口 | `getCurrentSelection(ctx)` → 当前完整 cell 对象（含 `full_input`） |
| 注入点 | `registerSelectionSink(fn)`，由未来执行层注册；当前**无调用方** |
| 事件出口 | `emitSelection(payload)`；payload ＝ `{ schema_version: 'gfig-ui/2.0', event: 'selection', selected: <完整 cell>, context: { primary_index, slot } }` |
| 当前行为 | **纯数据契约**。MUST NOT 渲染「下一步」按钮、MUST NOT 绑定任何点击事件、MUST NOT 主动调用、MUST NOT 调用下游智能体团队、MUST NOT 发起网络请求、MUST NOT 跳转页面 |
| 契约稳定性 | `selected` MUST 为完整 cell 对象，MUST NOT 降级为 id 或摘要 |

> 本轮订正要点：**可接入能力 ≠ 可见按钮**。前版把注入点绑到「下一步」按钮上，按钮无下游可去即成悬空冗余，已删除；能力保留在代码层，后续执行层接入时另立决策与独立模块，界面层届时再决定是否新增入口。此处刻意留空是**减法约束**，不是待补缺口。

## 八、完成判据（可验收）

| REQ ID | 判据 | 验证方式 |
|---|---|---|
| REQ-01 | 卡片数 = `primary_count × 3`（**6/9/12 随档位，默认 9**）全部可浏览，无缺格；每主 1 主位 + 2 备位 | 逐位滑动遍历；`normalize()` 卡片数断言 |
| REQ-02 | 每卡展示 `full_input` 全文，显式标注「完整原文」，无截断 / 省略号 / 摘要 / 关键词替代 | 长文本用例目视 + DOM 文本比对 |
| REQ-03 | 上下滑只改 `primaryIndex`、左右滑只改 `slotIndex`；单次手势轴向不变 | 45° 斜滑用例：MUST 只触发一个方向 |
| REQ-04 | 切换主结果后 `slotIndex` 归 1（回到该主结果本体） | 状态断言 |
| REQ-05 | 越界不回绕、不循环（`primaryIndex ∈ [0,2]`、`slotIndex ∈ [0,2]`） | 首末位继续滑动，游标钳制 |
| REQ-06 | 复制内容与当前卡 `full_input` 逐字一致 | `wx.getClipboardData` 比对 |
| REQ-07 | 界面**无任何「下一步」按钮**，卡片底部只有复制按钮；无下游调用 / 请求 / 跳转 | 代码审查 + 运行时抓包 |
| REQ-08 | 数据契约校验通过：每卡含非空 `full_input` 且 `content_kind = full_input`，`slot_index` 与 `slots` 位序一致 | `normalize()` 抛错即不通过 |
| REQ-09 | 界面无九宫格之外的 UI / 功能：无诊断、决策建议、兜底、误读风险、模糊度徽章；契约既无当前项目 PC 端 30 键字段，也无旧版 Skill 的 38 键字段 | 代码审查 + 两套字段白名单比对（见 §1.5） |
**REQ-09 订正注（2026-11-19 C1；2026-11-20 v2.0.0 补 chat 例外；不占 REQ ID）**：「无九宫格之外的 UI」限定为**功能域**：禁止的是诊断／建议／兜底／误读风险／模糊度徽章等 PC 功能区块；单卡结果视图与独立输入视图属九卡数据的呈现与发起，**不在 REQ-09 禁止之列**。**v2.0.0 新增唯一功能域例外＝`chat-view`（独立 AI 会话页）**：作为九宫格之外唯一白名单功能域纳入真源（§四 4.1），其「发送消息」按钮与输入页「生成九宫格」职责正交，禁止在会话页内嵌九宫格能力。其余九宫格外功能仍禁止。字段白名单禁令不变。取证另加 §四 4.1 组件白名单比对。（L3-5：原以「REQ-09 订正（…）」作伪 ID，改为不占 ID 的注记）
| REQ-10 | 数据出口为纯读取契约，未绑定任何 UI 事件、未主动调用 | 代码审查 |

**v1.0.0 增补判据（2026-11-19）**：

| REQ ID | 判据 | 验证方式 |
|---|---|---|
| REQ-11 | 结果页一次只渲染 1 张卡；导航项数 ＝ `cells.length`（6/9/12 随档位），当前项高亮、无文字、分层联动灰度；MUST NOT 同时渲染多卡 | DOM 断言 + E2E |
| REQ-12 | 输入页四态可达；错误态保留输入、不渲染半成品；档位只接受契约定义域（主结果数 ∈ {2,3,4}） | E2E 四态用例 + 非法档位负例 |
| REQ-13 | 视觉 token 单一来源定义、样式文件无硬编码色值／字号；正文／次文字／语义色对比度分档 ≥4.5:1；所有视图/卡片/按钮/标签栏/导航条均须有完整视觉实现 | 静态扫描 + 对比度实算 + 目视 |
| REQ-14 | 输入页生成成功后 **MUST 自动跳转结果页**（允许 `wx.redirectTo`／事件通道 + 导航），撤销「生成后点链接」二段式；跳转失败不得静默留在 result 态伪成功 | E2E：输入→生成→自动到结果页断言 |
| REQ-15 | 导航条 MUST NOT 带文字；分层联动（当前卡点高亮、同组左右灰度递减、跨组低灰度）；同层（A2/B2/C2）复用同一组三条点；左右切换同步 | DOM 文本断言（nav 内无 label）+ 目视 |
| REQ-16 | 卡片标签栏：右侧主备内容＋纵横轴依据，中部主题**固定左置**（设计阶段定死，运行时不得动态切换）；长文本不挤压右侧标识 | DOM 结构断言 + 目视 |

**REQ-07 订正注（2026-11-19）**：原句「无下游调用／请求／跳转」中的「跳转」特指**下游执行层跳转**（如「下一步」去消费结果）；**输入页生成后跳到结果页属本地页面导航，不在禁令内**。此澄清只界定 REQ-07 的适用范围，REQ-07 对下游消费的禁令不变。

## 九、待裁定与边界

| # | 待裁定 | 影响 |
|---|---|---|
| ~~D1~~ | ~~协议平级 9 格如何映射为「3 主结果 / 6 备选」层级~~ | **2026-11-12 已裁定（ben 采纳 C：引擎输出加主备字段）**：由引擎输出主备字段，UI 只消费、MUST NOT 自行推断；承载字段＝§2.1 的 `cells[].is_primary` / `primary_index` / `slot` / `slot_index`，**契约字段不变、MUST NOT 改写引擎真值源** |
| D2 | ~~小程序实现归属（决策项 7）~~ **已裁定＝仓内交付物**（2026-11-12）；引擎真值源迁仓（决策项 6）、云函数包落点仍待裁定 | 决策项 7 归 `INSTANCE.md §四`；`concept-model.md` §五/§七 对其余两项仍禁止默认 |
| D3 | 云端 AI 调用来源（`concept-model.md` §五 T4：须走允许来源，WorkBuddy 等工具不抵扣免费额度） | 不影响本文；影响后续云函数与联调 |
| **D6** | **新版是否沿用 `gficp-grid` 技能身份** | **已裁定：路线 1 留壳换芯**（技能名不变、原位重建；旧版全量归档）。落点 `~/.workbuddy/skills/gficp-grid/`；台账 A 类 6 处已标「契约已换版至 `pc-ui/1.0`」，0 处改指；3 个消费方语义比对见 `tests/evidence-pointer-audit.md`。见 `ADR-002` §五补充条款 A.1。现行契约 `pc-ui/1.0` 与 `gfig-ui/2.0` MUST NOT 混用 |
| ~~D4~~ | ~~「3左×3右备选」口径~~ | **本轮已裁定关闭**：3 主 + 6 备 = 9 卡，横向 3 位（左备 / 主 / 右备） |
| ~~D5~~ | ~~「完整原始输入」是否为契约冲突~~ | **本轮已降级关闭**：属展示层不变量（见 §2.3），非契约冲突 |

**本文明确不做**：~~视觉美化~~（**v1.0.0 起纳入本文 §4.1，此条作废**）、下游执行层及其触发按钮、云函数包、成长计划报名、引擎实现改写、小程序实现归属裁定、任何提交与发布动作。

### 9.1 裁定合并表（v0.8.0 现行状态）

| # | 决策点 | 状态 | 依据 |
|---|---|---|---|
| D-A | 形态① 四层资产落点 | **已裁②技能目录域** | ADR-002 accepted |
| D-B | 串行 or 优先级 | **已裁②P1/P2** | ADR-002 §二 D3 |
| D-C | 模板处置 | **已由后续发令改为「按仓内 PC UI 基准逆向重建」**（旧 Skill 全量归档、原位新建 8 件） | ADR-002 §五 A.2 变更流程 |
| D-D | 验证资产落点 | **已裁①仓内 `tests/`**；现行验收 `tests/verify_pc_ui.py` | ADR-002 §五 A.4 |
| **D6** | **留壳 / 退壳** | **已裁定：留壳换芯**（身份沿用、原位重建、0 处改指、A 类 6 处已标注） | ADR-002 §五 A.1 / `tests/evidence-pointer-audit.md` |
| D1 | 协议 9 格 → 主/备映射 | **已裁定：引擎输出加主备字段（C）**（2026-11-12） | §2.1 字段契约；UI 只消费不推断；MUST NOT 改写引擎真值源 |
| D2 | ② 实现归属（决策项 7） | **已裁定：仓内交付物（A）**（2026-11-12） | 与 `gfig-ui/2.0` 同仓，引用路径短 |
| D2′ | 决策项 6（真值源迁仓）／云函数包落点 | 待裁定 | `concept-model.md` §五/§七 禁止默认 |
| D3 | 云端 AI 调用来源 | 待裁定 | `concept-model.md` §五 T4 允许来源 |
| D7 | A4′ 双模板 A/B | **已 PASS**（U11，2026-11-23 复跑对齐） | `tests/INDEX.md` A11；`tests/evidence-a1-a7.md` U11；产物锚 `tests/evidence/pc-ui-a-variant.html` |

> **一句话**：D-A/D-B/D-C/D-D/D6 全部已裁；**D1 与决策项 7 于 2026-11-12 裁定（见上表）**；D3、决策项 6、云函数落点仍待裁定，不阻塞 P1；A4′ 已 PASS（U11，2026-11-23 收口）。裁定表为本文 §九唯一汇总。

## 十、修订记录

| 版本 | 日期 | 变更 |
|---|---|---|
| **1.1.0** | **2026-11-23** | **存量收口回写（OQ14 方案 A，ben 裁定一次清完）**：① TD-03 收口——§1.9.4 A4′ 行与 §9.1 D7 行由「待补」对齐为 **PASS（U11）**；证据 `tests/INDEX.md` A11、`tests/evidence-a1-a7.md` U11、产物锚 `tests/evidence/pc-ui-a-variant.html`；复跑 `tests/verify_pc_ui.py` 轨道 U1–U14 全 PASS、RC=0。② 输入页规格对齐代码 v3：§4.1 `input-view` 行字数上限 500→**10000**、撤销「档位三选」改为引擎五维定档；§档位定义域内「显式三档选择」句标注 v3 作废。历史正文（v1.0.0 订正注等）保留不回改；`gfig-ui/2.0` 契约字段集不变。 |
| **1.0.0** | **2026-11-11** | **PC 端技能改名（M-10）**：平台技能由 `gficp-grid` 改名为 **`foggy-requirement-disambiguator`**（中文名「模糊需求消歧器」／英文 Foggy Requirement Disambiguator），**不留旧名兼容别名**；仓内指针、仓外 3 消费方与技能治理登记一律改指新名，历史陈述不改写。**本契约（小程序 `gfig-ui/2.0`）的字段集、数据形状与隔离边界不变。** |
| **0.9.0** | **2026-11-11** | **PC 端网格结构改版（M-09）**：随 `pc-ui/1.0` v1.1.0，网格由「9/12 格」定为 **3 列 × N 行**（N∈{2,3,4} → 6/9/12 格），新增**主位＝列 2 全列**（主 2/3/4 格）与备位＝列 1+列 3 的主备结构、**轴向定向 R1–R3**（焦点轴在行、立场轴在列、列序由锚点决定）、量化判据补下沿一档（均分≤4→6 格）；第 4 列相关 6 键**直接删除**（38→32 键，**不留 reserved 兼容件**），生成层只生成当前 size 的可见行。规格增补 `docs/design/pc-ui-primary-scheme.md`；验收增补 U8。**本契约（小程序 `gfig-ui/2.0`）的 3 主 + 6 备 = 9 卡数据形状与 PC 端 9 格态同构，口径对齐。** |
| **0.8.0** | **2026-11-10** | **契约换版与单向派生（M-01/M-02/M-03/M-04/M-06）**：按 ben 发令「以仓内 PC UI 为基准逆向提炼、硬删旧 Skill、新建 Skill」与后续问题清单 M-01–M-08，把 `pc-grid/1.0` 规格及 12 键切片资产整体归档 `_archive/20261110-pc-grid-v070/`（标 `superseded`），现行唯一 `schema_version = pc-ui/1.0`（`docs/design/pc-ui-contract.md`，技能 `contract.json` 单向派生）。**D6 已裁定留壳换芯**（ADR-002 §五补充条款；A 类 6 处指针已标注、0 处改指）。§1.9.1/1.9.2/1.9.4 全面换版：A1–A7 判据改为 38 键、五区块、显隐保留、纯文本转义 + `GUIDE_TABLE` 白名单；轨道 R 原判据 5 项 FAIL 全部定性「判据需修订」、A2/A3/A5 未标已完成，轨道 U 7/7 PASS。§9.1 裁定表同步；结论前置、D6 行、版本基线表同步。验收与证据落 `tests/verify_pc_ui.py` / `tests/evidence-*.md`。**契约 `gfig-ui/2.0` 未变** |
| 0.1.0 | 2026-11-10 | 初版：订正 PC/小程序概念错误，定义 `gfig-ui/1.0` 契约、方向锁定手势、代码骨架、接口预留 |
| 0.2.0 | 2026-11-10 | 按用户 4 条澄清整体修订：① 补版本基线（引擎 v0.1.0、无 SemVer 演进、易混点）；② 切断 PC 端界面 / 38 键数据规范 / 5 区块功能，小程序只有九宫格；③ 结构定为 3 主 + 6 备 = 9 卡，横向 3 位、默认主位（D1 关闭）；④ 删除「下一步」按钮与 `onSelect`，接口改纯数据出口不绑定 UI；C1 降级为展示层不变量（D5 关闭）。契约版本同步 `gfig-ui/1.0` → `gfig-ui/2.0` |
| 0.3.0 | 2026-11-10 | **实体边界订正**：用户澄清「平台 Skill 非当前项目；当前项目半开发，最后版本 PC 端 UI 为基准，＝一个数据模型（占位符）＋一个硬编码或前端 UI 视图模板」。实测判定源目录 7 份 HTML **为硬编码**（活占位符 0、`{{KEY}}` 仅在注释、9/9 格内容与 `vars.json` 逐字一致）；新增 §1.1.1 PC 端版本演进表、§1.5 三实体对照；订正 6 处旧表述。契约未变 |
| 0.4.0 | 2026-11-10 | **二次订正（用户 4 点）**：① 核验源目录 10 份记忆；② **撤销「项目无模板 / 全是硬编码」** —— 实测 `template.html` **11,348 B / 37 活占位符** ＋ `render.py` 真实存在（Skill 目录），源目录与本仓只是其**渲染产物**；新增 §1.6 迁移核验（38 文件 → 20 迁 / 18 未迁，4 个模板体系资产均未入本仓、非迁移遗漏）；③ 用户裁定 **Skill 为准备弃用的旧版**，新版实现模式 / 流程 / 兜底 / UI 均不同且**无落盘实体**，规范不再锚定旧版 v0.1.0；④ 新增 §1.7 压缩记忆核验（初版误判为「结构无压缩」）。契约未变 |
| 0.4.1 | 2026-11-10 | **§1.7 重判（用户补充两段示例 + 第 5 问）**：**撤销 0.4.0 的「无压缩」判定** —— 上轮只测 DOM 元素结构属测错层。实测用户两段示例逐字命中：`gficp-v4-reflection-test.html`＝简化压缩版（诊断区 347 字，单行箭头 5W1H）、`gficp-dashiju-requirement.html`＝未压缩版（734 字，完整 Markdown 表格）。诊断区文本量演进 335→309→730→**347(V4)**→**120(block5)**→**734(最后版本)**，为「展开→压缩→再展开」，**最新版本未压缩**。区块 5 有无与用户描述一致。记忆只记载 V3→V4→V5 的引擎/区块演进，**无诊断区压缩记载**——不是记忆错，是记忆没有这一层，只能从 HTML 产物取证。另消化 1 条双编号 lint 告警 |
| 0.5.0 | 2026-11-10 | **退役边界重构（用户指出直接冲突）**：**撤销「Skill 6 件全属旧实现、整体退役」** —— 该判定把 `render.py` 一并划为退役对象。实测其为 stdlib-only 通用机制（CLI/stdin/替换/残留扫描/漏填告警），仅 `SCHEMA` 38 键与 9/12 格显隐为 GFICP 专有常量 → **机制复用、schema 替换**。新增 §1.8（可复用边界、6 件逐件裁定、身份路线两分、平台退役先例、执行前提）。同步结论前置、§1.5、D6、索引 |
| **0.7.0** | **2026-11-10** | **破坏性修订（ben 发令，四项决策 D-A②/D-B②/D-C②/D-D①）**：① **撤销 v0.6.0 串行定稿**，形态顺序改 **P1（① Skill）/ P2（② 小程序）优先级**，写明「资源聚焦、**非技术依赖**」；② **推翻「旧 `template.html` 改造复用」**，改为 **新写模板**，旧模板与 6 份硬编码 HTML 定位为规划与实现参考、不进运行时链路（同步结论前置 / §1.5 / §1.8 开头 / §1.8.2 / §1.8.3 / §1.9.2 / D6 共 7 处）；③ 落 **ADR-002**（accepted）＋ **`pc-grid-contract.md`**（`pc-grid/1.0`，含 `schema_version` 与三向无交叉白名单），更新 `engine/README.md` 指针，建 `docs/design/asset-pointer-inventory.md` 全量指针台账（订正「7 处」为实测 12 处）；④ **补 §2.1 形态 ② 作用域限定**（U8 承诺未落地项）；⑤ **订正计数**：全文原先「把 7 个 fixtures 文件全称为硬编码页」的错误口径 →「**6 份硬编码 HTML ＋ 1 份 30 键变量 JSON**」，§1.7 DOM 统计排除 JSON；⑥ **消解 §1.8.1↔§1.9.2 渲染器边界矛盾**（显隐规则与 `SCHEMA` 两项都替换）；⑦ **A1–A7 判据重写**：改正 A4 方向为「同一模板换数据 → 输出改变」，补 HTML 转义 / 残留占位符 / 漏填告警 / 确定性，A6 台账由 `docs/INDEX.md` 改指 `tests/INDEX.md`；⑧ 方案对比补维度与方案 D，B 的否决理由由「可能耦合」降级为风险登记并给可证伪依据；⑨ 消化 3 处双编号存量，§1.9 声明为 SSOT 唯一真源；⑩ 验证资产入仓（`tests/` 19 项断言 + lint + golden + 快照），原「19 项断言／17 WARN」外部基线作废。**契约 `gfig-ui/2.0` 未变**；本版对形态 ① 的模板处置与推进顺序为破坏性变更，对形态 ② 契约非破坏性 |
| 0.6.0 | 2026-11-10 | **四层解耦定稿（方案 A）**：用户裁定新版实例化形态分 ① Skill（输出 PC 端网页模板，当前推进）／② 小程序（① 完成 Skill 替代后才推进）；**调整不是推翻重来，是分层解耦＋复用旧渲染器**。新增 §1.9：两形态与推进顺序、四层（数据模型 / UI 视图模板 / 渲染器 / 流程）解耦表、方案 A/B/C 对比与采纳 A、硬编码 HTML 定位为「UI 视图模板规划与实现参考」、A1–A6 完成判据。**订正上一轮 4 处冲突**：原写「旧 `template.html` 退役 / 不得复用 / 旧模板旧流程退役不迁移」，改为**改造复用**（去旧 5 区块、按新版九宫格重写、保留活占位符）；旧 `SKILL.md` 流程改为**改写复用**；§1.3 与 §2.1 的禁用明确限定于形态 ②。PC 端新契约与 `gfig-ui/2.0` MUST NOT 混用。同步结论前置、§1.5、§1.8.2/1.8.3、D6、索引。**契约 `gfig-ui/2.0` 未变，非破坏性变更** |

> **迁移路径**：`gfig-ui/1.0` → `gfig-ui/2.0` 为破坏性变更（`variant_count` → `grid.slots`、`is_primary` 判定从 `variant_index===0` 改为 `slot==="primary"`、默认游标 0→1）。v0.1.0 尚无实现资产，故无存量数据需迁移；任何按 v0.1.0 编写的样例 MUST 按 §2.1 重写。**v0.2.0 → v0.3.0 不动契约，无需迁移。**
