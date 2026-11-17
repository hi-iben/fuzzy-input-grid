---
title: PC 端九宫格 UI 契约 `pc-ui/2.0`（运行时为真源；本文为规格镜像与决策记录）
id: fig-pc-ui-contract
type: spec
asset_class: doc
domain: ui-design
status: active
level: v2.0
version: 2.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-18
tags: [PC端, 九宫格, 占位符契约, 运行时真源, pc-ui/2.0, FALLBACK_OPTIONS, 互斥选项, fail-closed, D1收口]
---

# PC 端九宫格 UI 契约 `pc-ui/2.0`

> **结论前置（D1 收口后现行口径）**：形态①（PC 端 Skill）字段级定义的**唯一真源是运行时** `~/.workbuddy/skills/foggy-requirement-disambiguator/contract.json`（`schema_version = pc-ui/2.0`，`definition_holder = runtime`，33 键）。本文是**规格镜像＋决策记录**：字段值以运行时为准，本文 MUST NOT 独立新增或改写字段；`render.py --schema` 是运行时导出。二者不一致时以运行时契约为准，并把差异登记为 D1 复发。全仓现行唯一 `schema_version = pc-ui/2.0`；`pc-ui/1.0`（及更早 `pc-grid/1.0`）已标 `superseded`，仅作历史。形态② `gfig-ui/2.0` 与本文并行、MUST NOT 混用。
>
> **v2.0.0 变更说明（2026-11-18，D1 收口 Step 1+2）**：ben 一次裁决选 **A（运行时为真源）**，据 T2 §7 四步收口。本版把 §一～§八由「唯一规格真值源／32 键／1.0」就地改写为 2.0 镜像：① 真源归属改为运行时（与 A 裁决一致）；② 键集 32→33，增 `FALLBACK_OPTIONS`；③ 补 `cell_options`（单格互斥 2–4 项）与 `fallback_options`（兜底选项组，正文与选项至少一非空）；④ grid 项补 `allowed_sizes`／`illegal_size_policy: reject`／`scope_policy: reject`；⑤ 校验口径全部 fail-closed。原 1.0 决策脉络保留于 §九引用、ADR-002 与审计报告，不复制第二份字段表。

## 一、基准层级（D1 后重述）

| 层级 | 实体 | 定位 |
|---|---|---|
| **字段唯一真源** | `~/.workbuddy/skills/foggy-requirement-disambiguator/contract.json` | 运行时持有定义；`definition_holder: "runtime"`；本文与 `--schema` 都是它的镜像/导出 |
| 规格镜像与决策记录 | **本文** `docs/design/pc-ui-contract.md` | 描述字段语义、机制与判据；不具独立字段定义权；与运行时不一致时以运行时为准并登记 D1 复发 |
| 运行时导出 | `render.py --schema` | 从运行时契约导出键表；与 `contract.json.placeholders` 逐字一致 |
| 结构逆向来源 | `tests/fixtures/` 下 **6 份 PC 端 HTML 成品页** + `gficp-dashiju-vars.json` | **规划与实现参考**；不进运行时链路，运行时 MUST NOT 读取或 import |
| 时间线佐证 | `20260328024359/.workbuddy/memory/` 历史日志 | 只说明演进先后，不作规格依据 |

> 6 份 HTML 是硬编码渲染产物（活占位符 0），只提取结构事实。基准纠偏（离群页降级、真基准取完整指令页）保留为设计决策，见 `pc-ui-primary-scheme.md` 与 `references/design-basis.md`（运行时目录内，不进本仓）。

## 二、契约字段（33 键）

字段清单以运行时 `contract.json.placeholders` 为唯一依据，本文按组列示（类型、必填、形态由运行时 `required`／`content_form` 定义，本文不另立第二份取值表）：

| 组 | 键 | 说明 |
|---|---|---|
| 元信息 | `RAW_INPUT` `UPDATED_AT` `FUZZY_LEVEL` `FUZZY_CLASS` `GRID_SIZE_CLASS` | `UPDATED_AT` 由数据提供；`GRID_SIZE_CLASS` ∈ {6,9,12}，非法值拒绝 |
| 诊断 | `DIAGNOSIS_TEXT` | 区块 1 全文；两种粒度（`compact`／`expanded`）见 §四 |
| 轴标签 | `ROW_A` `ROW_B` `ROW_C` `ROW_D` | 焦点＝方案的面；`ROW_D` 仅 12 格档 |
| 轴标签 | `COL_1` `COL_2` `COL_3` | 立场＝方案；列恒 3，`COL_2` ＝主列。第 4 列 6 键已删除，不留 reserved |
| 格位 | `C_A1…C_C3` `C_D1…C_D3` | 9 格档必填 9 键；12 格档全 12 键；格内容可为「前缀 + 单格互斥选项组」 |
| 标记 | `DEFAULT_CELL` | 主位首格 `C_A2` 的契约标记；MUST NOT 把 A1 呈现为默认/主位 |
| 区块 3 | `GUIDE_TITLE` `GUIDE_TABLE` | `GUIDE_TABLE` 为**唯一** `trusted_html` 白名单字段 |
| 区块 4 | `FALLBACK_TITLE` `FALLBACK_TEXT` `FALLBACK_OPTIONS` | **2.0 增键**：兜底正文 ＋ 兜底选项集；两者至少一非空，皆空拒绝渲染 |
| 区块 5 | `RISK_TITLE` `RISK_TEXT` | 条件输出；纯文本 |

必填 13 键（运行时 `required`）：`RAW_INPUT` `UPDATED_AT` `DIAGNOSIS_TEXT` `GRID_SIZE_CLASS` + 9 个 9 格格位（`C_A1…C_C3`）。

**值类型总则**：除 `GUIDE_TABLE` 外一律纯文本，渲染经 `html.escape(quote=True)`；白名单值 MUST 由 Agent 生成且不含 `script`／`on*` 属性，渲染器仍做危险标签扫描。

## 二·补、内容形态契约 `content_form`（运行时持有）

形态判据的**唯一定义在运行时 `contract.json.content_form`（version 2.0）**，本表为镜像，不另立阈值：`cell_text`（成品文本，禁「产物：/产出：/交付物：」等元描述，≥80 字）、`fallback_text`（完整成品稿，禁「骨架/最小重组稿」，需分节，≥4 行／≥120 字）、`diagnosis_text`（五个必需标记＋量化规则唯一措辞「均分≤4→6 格；4<均分≤6→9 格；均分>6 或任一维≥8→12 格」）、`risk_text`（≥5 行）、`raw_input`（`verbatim`，≥40 字，禁摘要/省略标记）。违反即 `RC=2` 拒绝渲染。

> 阈值沿革：格位 `<80` 拒绝；兜底 `<4` 行拒绝；`raw_input.min_chars` 2026-11-17 由 200 下调为 40（真实输入 78–158 字，长度不是保真证据，反摘要化由 `forbidden_regex` 承担）。这些数值以运行时为准。

## 三、区块结构（五区块固定顺序）

| # | 区块 | 标题占位符 | 内容占位符 |
|---|---|---|---|
| 1 | 输入诊断与模糊量化 | 模板静态文本 | `DIAGNOSIS_TEXT` |
| 2 | 九宫格成品指令矩阵 | 无 h3 | 格位 + 轴标签 |
| 3 | 使用与决策建议 | `GUIDE_TITLE` | `GUIDE_TABLE` |
| 4 | 兜底自答 | `FALLBACK_TITLE` | `FALLBACK_TEXT` + **`FALLBACK_OPTIONS`** |
| 5 | 潜在混沌模糊错误清单及修正建议 | `RISK_TITLE` | `RISK_TEXT`（条件输出） |

运行时 `sections[].placeholders` 与上表逐项一致；区块 5 为 2026-07-14 新增，区块 2 无 `<h3>`。

## 四、诊断区两种粒度

`diagnosis_modes = ["compact", "expanded"]`。压缩态（默认）单行标记串、无 Markdown 标题；展开态含 `## 区块 1` + Markdown 表格。模板用 `white-space: pre-wrap` 承载两种形态，不限制内容粒度。实测文本量演进 `335→309→645→262→120→734`（末版展开态）属历史事实，不作现行约束。

## 五、网格与交互机制

### 5.1 结构：3 列 × N 行（9±3）

`allowed_sizes = ["6","9","12"]`；格数 = N×3。列恒 3（立场轴＝方案），行＝焦点＝方案的面，N∈{2,3,4}。主位＝列 2 全列，备位＝列 1＋列 3，主备合计＝格数。第 4 列 6 键已删（修掉 12 档实渲染 16 格缺陷），不留 reserved。**非法 size MUST 拒绝渲染（`illegal_size_policy: reject`），MUST NOT 静默按 9 渲染。**

### 5.2 显隐规则

三档 `grid-template-columns` 一律「80px 标签列 + 3 内容列」；显隐由 CSS class 驱动（`.grid-6 .r-C/.r-D`、`.grid-9 .r-D` 隐藏），MUST NOT 新增占位符键。

### 5.3 主位语义与轴向规则

主位可见（高亮 + 列头「主」）；认领路径＝先主列后备列。R1 焦点在行、立场在列；R2 焦点按轴序取前 N；R3 列序由锚点决定（最优立场置列 2）。锚点不占格位。

### 5.4 生成范围与越界拦截

只生成当前 size 的可见行（6→A/B，9→A/B/C，12→A/B/C/D）。**当前 size 之外格位出现非空内容 MUST 拒绝渲染（`scope_policy: reject`）**，空值不算违规。

### 5.5 量化判据

均分 ≤4 → N=2（6 格）；4<均分≤6 → N=3（9 格）；均分>6 或任一维≥8 → N=4（12 格）。措辞 MUST 含「或任一维≥8」，MUST NOT 写成「且」。

### 5.6 单格互斥选项（`cell_options`，2.0 机制）

分隔符 `\n- `，每格 2–4 项，`selection: single`；同格选中一项时其余 MUST 取消选中（跨格不互斥）；复制时若有选中项复制该项，否则复制整格文本。渲染形状＝前缀段落纯文本 + 其后每条为独立可点选条目，同格共用互斥组。选项数越界 / 同格双选 → 拒绝。

### 5.7 兜底选项集（`fallback_options`，2.0 机制）

分隔符 `\n- `，2–4 项，单选；无任何格位命中或大面积空缺时 MUST 非空且 ≥ `min_count`；`FALLBACK_TEXT` 与 `FALLBACK_OPTIONS` 至少一个非空，两者皆空 → 拒绝。与格位选项分属不同互斥组。

### 5.8 交互

`copyCell(id)` 复制、互斥组点选、`selected` 高亮；`DOMContentLoaded` 时把格内容开头第一个 `【…】` 标题移到格标签并剥离（仅匹配开头）。

## 六、`GUIDE_TABLE` 白名单与安全判据

仅 `GUIDE_TABLE` 为 `trusted_html`；危险标签 `<script`/`<iframe`/`<object`/`<embed`/`on*=`/`javascript:` 命中即拒绝渲染（RC≠0）。注入面：①标签名 ②事件属性 ③伪协议 URL ④注释内闭合绕过 ⑤实体二次解码；渲染器覆盖 ①②③，④⑤ 为已知残余面（不新增白名单字段时不触发）。其余字段全转义，含 `RISK_TEXT`。白名单值 MUST 由 Agent 依矩阵生成，MUST NOT 透传用户原始输入。

## 七、校验口径（fail-closed）

| 检查 | 期望 |
|---|---|
| `--schema` 输出 | 与运行时 `contract.json.placeholders` **33 键逐字一致** |
| 必填完整性 | 13 键任一缺失/空 → 拒绝（非零退出） |
| 类型 | 非 string 值 → 拒绝，`RC=2` |
| `schema_version` | 非 `pc-ui/2.0` 或缺版本 → 拒绝（MUST NOT 放行 `None`），`RC=2` |
| 非法 size | 不在 {6,9,12} → 拒绝，MUST NOT 按 9 渲染，`RC=2` |
| 越界生成 | 当前 size 外格位非空 → 拒绝，`RC=2` |
| 选项数/互斥 | 单格或兜底选项 <2 或 >4、同格双选 → 拒绝，`RC=2` |
| 兜底双空 | `FALLBACK_TEXT` 与 `FALLBACK_OPTIONS` 皆空 → 拒绝，`RC=2` |
| `content_form` 前置校验 | 形态违反 → `RC=2`；合规放行（阈值见 §二·补，以运行时为准） |
| HTML 转义 / 残留占位符 / 确定性 | 纯文本字段 5 类危险字符全实体化；去注释后 `{{[A-Z0-9_]+}}` 零命中；同 data+template 两次渲染字节相同 |
| 结构不变式 | 三档列恒「80px + 3×1fr」；无第 4 列残留；size↔行数 6→2/9→3/12→4；主备合计＝格数 |

## 八、隔离声明（与形态②）

`gfig-ui/2.0` 的字段集、数据形状（3 主+6 备=9 卡）、交互、运行时与本文完全不同。两契约共享 `schema_version` 协议保留字但取值不同（`pc-ui/2.0` vs `gfig-ui/2.0`），MUST NOT 互相映射。本文 32→33 键沿用基准 UI 逆向所得旧键名＋2.0 增键，属刻意结构命名，不构成与旧契约混用。

## 九、引用关系

- 上位决策：`docs/decisions/ADR-002-pc-skill-asset-placement.md` §五（D6 留壳换芯）＋本件 v2.0.0 变更说明（D1 选 A 裁决）。
- **字段唯一真源**：`~/.workbuddy/skills/foggy-requirement-disambiguator/contract.json`（运行时；不进本仓）。
- 运行时导出：`render.py --schema`；规格增补：`docs/design/pc-ui-primary-scheme.md`。
- 结构参考：`tests/fixtures/` 6 份 HTML（不入运行时链路）。
- 验收与证据：`tests/verify_pc_ui.py`（2.0 轨）、`tests/evidence-a1-a7.md`。
- 已取代：`pc-ui/1.0`（历史）、`_archive/20261110-pc-grid-v070/`（`pc-grid/1.0`）。
- 同类互引：`docs/design/miniprogram-ui-spec.md` §1.9、`docs/INDEX.md`（K2）。
