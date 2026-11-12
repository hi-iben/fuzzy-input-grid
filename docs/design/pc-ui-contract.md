---
title: PC 端九宫格 UI 契约 pc-ui/1.0（唯一规格真值源）
id: fig-pc-ui-contract
type: spec
asset_class: doc
domain: ui-design
status: active
level: v1.0
version: 1.2.0
language: zh-CN
owner: ben
updated_at: 2026-11-11
tags: [PC端, 九宫格, 占位符契约, 逆向提炼, 单向派生, 主位, 方案组]
---

# PC 端九宫格 UI 契约 `pc-ui/1.0`

> **结论前置**：本文是形态①（PC 端 Skill）**唯一的规格真值源**。技能目录 `~/.workbuddy/skills/foggy-requirement-disambiguator/contract.json` 由本文**单向派生**，MUST NOT 独立增改契约字段。全仓唯一现行 `schema_version` = **`pc-ui/1.0`**；`pc-grid/1.0`（v0.7.0）已标 `superseded`，见 `_archive/20261110-pc-grid-v070/`。`gfig-ui/2.0`（形态②小程序）与本文并行、MUST NOT 混用。
>
> **v1.1.0 变更（M-09）**：① 网格结构定为**3 列 × N 行**（列＝立场＝方案，行＝焦点＝方案的面，N∈{2,3,4} → 6/9/12 格），修掉「12 档实渲染 4 列 × 4 行＝16 格」的缺陷；② 引入**主位＝列 2 全列**与备位＝列 1＋列 3 的主备结构；③ 补**轴向定向**（焦点在行、立场在列）与**列序由锚点决定**两条语义规则；④ 量化判据补下沿一档（均分≤4→N=2）；⑤ 第 4 列相关 **6 键（`COL_4`/`COL_4_VISIBLE`/`C_A4`/`C_B4`/`C_C4`/`C_D4`）直接删除，键集 38→32，不留 reserved 兼容件**。增补规格见 `docs/design/pc-ui-primary-scheme.md`。

## 一、基准层级（M-04 订正）

| 层级 | 实体 | 定位 |
|---|---|---|
| 规格真值源 | **本文** `docs/design/pc-ui-contract.md` | 唯一权威；产物是契约条文 |
| 运行时契约 | `~/.workbuddy/skills/foggy-requirement-disambiguator/contract.json` | 由本文派生的机器可读副本 |
| 结构逆向来源 | `tests/fixtures/` 下 **6 份 PC 端 HTML 成品页** + `gficp-dashiju-vars.json` | **规划与实现参考**；用于逆向出 DOM 结构、格位命名、区块顺序、占位符键名。**不进运行时链路**，运行时 MUST NOT 读取或 import 这些文件 |
| 时间线佐证 | `20260328024359/.workbuddy/memory/` 的 06-30 / 07-06 / 07-14 / 07-15 日志 | 只说明演进先后，不作为规格依据 |

> 6 份 HTML 是**硬编码渲染产物**（去注释后活占位符全为 0）。本文只从中提取结构事实，不复用成品内容。
>
> **基准纠偏（M-09）**：主基准取 `gficp-v4-reflection-test.html`（诊断区压缩态 262 字）与 `gficp-dashiju-requirement.html`（展开态 734 字），二者格位均为**含实质内容的完整指令**（平均 114.6 / 81.6 字）。`gficp-block5-test.html` **降级为「区块 5 存在性 ＋ 压缩态」的测试页样本，不参与形态判据**——它是 2026-07-14 用示例输入「帮我做个高效的用户系统」做的区块 5 注入验证页，格位为 12–16 字空动词短语（平均 13.7 字），属 6 份中的离群值（其余 5 份为 82–118 字）。时间线佐证：`.workbuddy/memory/2026-07-14.md` 记载「落地改动（V4→V5）」与「实测：`fill_gficp.py` 用真实模板＋示例输入生成 `gficp-block5-test.html`，risk-section 正确注入」。

## 二、契约字段（32 键）

| 组 | 键 | 类型 | 必填 | 说明 |
|---|---|---|---|---|
| 元信息 | `RAW_INPUT` | string | 是 | 用户原始模糊输入 |
| 元信息 | `UPDATED_AT` | string | 是 | 生成时间，**由数据提供**；渲染器 MUST NOT 注入当前时间 |
| 元信息 | `FUZZY_LEVEL` | string | 否 | 模糊等级展示文本 |
| 元信息 | `FUZZY_CLASS` | string | 否 | 徽章样式类后缀（纯字母，渲染进 class） |
| 元信息 | `GRID_SIZE_CLASS` | string | 是 | `"6"` / `"9"` / `"12"`（M-09 扩下沿） |
| 诊断 | `DIAGNOSIS_TEXT` | string | 是 | 区块 1 全文，压缩态或展开态均可（见 §四） |
| 轴标签 | `ROW_A` `ROW_B` `ROW_C` `ROW_D` | string | 否 | 行标签（焦点＝方案的面）；`ROW_D` 仅 12 格档 |
| 轴标签 | `COL_1` `COL_2` `COL_3` | string | 否 | 列标签（立场＝方案）；**列恒 3**，`COL_2` ＝主列 |
| 格位 | `C_A1…C_C3` `C_D1…C_D3` | string | 9 格档必填 | 完整、可直接使用的成品指令；MUST NOT 为摘要/关键词/占位文本 |
| 标记 | `DEFAULT_CELL` | string | 否 | **主位首格 `C_A2` 的契约标记**；页脚显示「主位＝列 2 全列」；MUST NOT 把 A1 呈现为默认/主位（M-11 订正） |
| 区块 3 | `GUIDE_TITLE` | string | 否 | 使用与决策建议标题 |
| 区块 3 | `GUIDE_TABLE` | **HTML 片段** | 否 | **唯一可信 HTML 字段**，见 §六 |
| 区块 4 | `FALLBACK_TITLE` `FALLBACK_TEXT` | string | 否 | 兜底自答，纯文本 |
| 区块 5 | `RISK_TITLE` `RISK_TEXT` | string | 否 | 误读风险清单，纯文本（陷阱→触发信号→修正建议） |

必填键共 13：`RAW_INPUT` `UPDATED_AT` `DIAGNOSIS_TEXT` `GRID_SIZE_CLASS` + 9 个 9 格格位。

**值类型总则**：除 `GUIDE_TABLE` 外，所有值 MUST 为**纯文本**（不得含 HTML 片段、`<script>`、`on*` 属性、Markdown 表格作为富结构）。渲染时 MUST 经 `html.escape(quote=True)`。

## 二·补、内容形态契约 `content_form`（M-11 机检化）

> 结构正确不等于内容正确。`content_form` 声明每个内容字段**必须长成什么形态**，由 `render.py` 在渲染前强制校验，违反即拒绝渲染（`RC=2`）。规则均为形态判据，不针对具体文案。

| 字段 | 形态要求 | 机检判据 |
|---|---|---|
| 格位 `C_*` | **成品文本**：直接给出可复制使用的内容本身；MUST NOT 为关于该内容的做法说明 | 命中 `产物：`／`产出：`／`交付物：`，或【标题】后紧跟「把／按／写明／列出／给出／拆成／设计／梳理」→ 拒绝；`< 80 字` → 拒绝 |
| `FALLBACK_TEXT` | **完整的、可直接复制的成品稿正文**；MUST NOT 为箭头串骨架 | 命中 `骨架`／`最小重组稿` → 拒绝（前缀匹配，MUST NOT 加「是」等后缀限定）；无换行分节（换行后为 `#` 标题或 `1.`／`1、` 编号）→ 拒绝；`< 4 行` → 拒绝 |
| `DIAGNOSIS_TEXT` | 压缩态 5 行；量化行 MUST 复述契约规则；可推断项 MUST 标注依据 | MUST 含 `5W1H补全`／`锚点`／`量化：`／`或任一维≥8`／`依据` 五个标记；缺一 → 拒绝 |
| `RISK_TEXT` | 条件输出时为分行清单 | `< 5 行` → 拒绝 |
| `RAW_INPUT` | **逐字忠实**于用户输入，禁止摘要化 | 契约声明 `fidelity: verbatim`；数据层由生成方保证，`min_chars` 兜底防整段替换 |

> **禁用词按前缀匹配**：`FALLBACK_TEXT` 的 `forbidden_regex` 声明的是骨架标记词本身（`骨架`／`最小重组稿`），MUST NOT 收窄为「`最小重组稿是`」这类带后缀的字面串——否则改用「最小重组稿·」或「最小重组稿（草稿）」即可绕过机检。拦截对象是「把兜底写成骨架」这一形态，不是某个具体句子。

> **量化规则唯一措辞**：`均分≤4 → N=2（6 格）；4<均分≤6 → N=3（9 格）；均分>6 或任一维≥8 → N=4（12 格）`。诊断区 MUST 含 `或任一维≥8`，MUST NOT 写成「且」。
>
> **推断依据**：5W1H 中「可推断项」MUST 附「（依据：…）」；诊断区 MUST 出现 `依据` 标记。

## 三、区块结构（五区块固定顺序）

顺序取自仓内末版 HTML 的 `<h3>` 实测序列：

| # | 区块 | 标题占位符 | 内容占位符 |
|---|---|---|---|
| 1 | 输入诊断与模糊量化 | 模板静态文本 | `DIAGNOSIS_TEXT` |
| 2 | 九宫格成品指令矩阵 | 无 h3 | 格位 + 轴标签 |
| 3 | 使用与决策建议 | `GUIDE_TITLE` | `GUIDE_TABLE` |
| 4 | 兜底自答 | `FALLBACK_TITLE` | `FALLBACK_TEXT` |
| 5 | 潜在混沌模糊错误清单及修正建议 | `RISK_TITLE` | `RISK_TEXT`（条件输出） |

- 区块 5 为 2026-07-14 新增（V4→V5），追加在兜底之后；V4 及更早版本只有 4 区块。
- 区块 2 不产生 `<h3>`，是独立 `.grid` 容器。

## 四、诊断区两种粒度

| 形态 | 来源 | 特征 |
|---|---|---|
| **压缩态（默认）** | `gficp-v4-reflection-test.html`（262 字）/ `gficp-block5-test.html`（120 字） | 单行 `5W1H补全：谁→… \| 什么→…` + `锚点（离散度低→单锚点）` + `量化：目标(4)…→平均4.2→9格(3×3)` + `维度（4D池选2轴）`；无 Markdown 标题/表格 |
| **展开态（可选）** | `gficp-dashiju-requirement.html`（734 字） | `## 区块 1` + `### 5W1H 补全` + Markdown 表格 + `### 锚点` / `### 模糊评分` / `### 维度标签` |

实测诊断区文本量演进：`335 → 309 → 645 → 262 → 120 → 734`，为「展开 → 压缩 → 再展开」；**末版回退为展开态**。模板用 `white-space: pre-wrap` 承载两种形态，不限制内容粒度。

## 五、网格与交互机制（M-09 重写）

### 5.1 结构：3 列 × N 行

- **列恒 3**，承载**立场轴＝方案**；**行＝焦点轴＝方案的面**，行数 N∈{2,3,4}。
- 格数 ＝ N×3：6 格（2 行）／9 格（3 行）／12 格（4 行）。
- **主位＝列 2 全列**（`C_A2`／`C_A2 C_B2`／`C_A2 C_B2 C_C2 D2`），**备位＝列 1 ＋ 列 3**。主备合计＝3×行数＝格数。
- **第 4 列相关键已删除**：3 列结构不需要第 4 列，`COL_4`/`COL_4_VISIBLE`/`C_A4`/`C_B4`/`C_C4`/`C_D4` 六键**直接删除**，键集 38→32，**不留 reserved 兼容件**。**修正前**：12 档启用第 4 列且 `ROW_D` 与之共用 `col-4` 类，实渲染 4 列 × 4 行＝**16 格**，与判据「12 格(4×3)」不符。

### 5.2 显隐规则

- 三档 `grid-template-columns` 一律为 **「80px 标签列 + 3 内容列」**（`grid-6` / `grid-9` / `grid-12` 同值）。
- 显隐**由 CSS class 驱动**：每格与行标签带 `r-A`/`r-B`/`r-C`/`r-D` 语义 class；`.grid-6 .r-C, .grid-6 .r-D {display:none}`、`.grid-9 .r-D {display:none}`。**MUST NOT 新增占位符键**。

### 5.3 主位语义与轴向规则

- 主位 MUST 在界面上**可见**（高亮边框/底色 ＋ 列头「主」标记），备位弱化；用户认领路径＝先扫主列 → 不命中再扫备列，区块 3 MUST 反映此路径。
- **R1 轴向**：焦点轴 MUST 在行、立场轴 MUST 在列（否则主列退化为「同一主题的多立场」，方案不完整）。
- **R2 焦点取值**：按轴序取前 N 个（N=4 取全 4）。
- **R3 列序**：列序由**锚点**决定——锚点最优立场置列 2（＝主列），其余置列 1/3。
- **锚点不占格位**：全部格位均为成品指令；A1 不再挂「默认」徽标。

### 5.4 生成范围

- 生成层**只生成当前 size 的可见行内容**（6→A/B 两行、9→A/B/C 三行、12→A/B/C/D 四行），**不生成被裁剪行的内容**；渲染层按 `GRID_SIZE_CLASS` 裁剪显示行数。切换档位需重新生成对应档位的行内容。

### 5.5 量化判据（输出几行）

| 条件 | N | 格数 | 主/备 |
|---|---|---|---|
| 5 维均分 ≤ 4 | 2 | 6 | 主 2 / 备 4 |
| 4 < 均分 ≤ 6 | 3 | 9 | 主 3 / 备 6 |
| 均分 > 6 或任一维 ≥ 8 | 4 | 12 | 主 4 / 备 8 |

- 既有判据原文（旧版 SKILL.md 与 `_quarantine/gficp-engine-refined.md` 两处一致）：「平均分 ≤ 6 → 9 格 (3×3)」「平均分 > 6，或任一维度 ≥ 8 → 12 格 (4×3)」——**12 格＝4 行 3 列**，第 4 列从不存在。M-09 仅补下沿一档（均分≤4→2 行）。

### 5.6 交互

`copyCell(id)` 点击复制、`selected` 高亮；`DOMContentLoaded` 时提取格内容开头第一个 `【…】` 标题移到格标签并从内容剥离（仅匹配开头，防内部括号错乱）。

## 六、`GUIDE_TABLE` 白名单与安全判据（M-06）

基准 UI 中 `GUIDE_TABLE` 承载 `<table>` 富文本，全量转义会破坏区块 3 结构。故设**唯一** `trusted_html` 白名单字段，并配以下安全判据：

| 判据 | 要求 |
|---|---|
| 白名单范围 | 仅 `GUIDE_TABLE`；新增白名单项 MUST 先修订本文 |
| 危险标签拦截 | 命中 `<script` / `<iframe` / `<object` / `<embed` / `on*=`（任意事件属性）/ `javascript:` 即**拒绝渲染**（RC≠0） |
| 注入面清单 | ① 标签名 ② 事件属性 ③ 伪协议 URL ④ 注释内闭合绕过 ⑤ HTML 实体二次解码 —— 渲染器当前覆盖 ①②③；④⑤ 记为已知残余面，不新增字段时不触发 |
| 其余字段 | 一律 `html.escape(quote=True)`，含 `RISK_TEXT`（基准中为纯文本，非 HTML 片段） |
| 来源约束 | 白名单值 MUST 由 Agent 依据矩阵内容生成，MUST NOT 直接透传用户原始输入 |

> 与旧 `pc-grid/1.0` §二「值 MUST 纯文本、旧 GUIDE_TABLE/RISK_TEXT 富文本随旧契约退役」的冲突，已随该规格标 `superseded` 消解；本文为唯一现行条文。

## 七、校验口径

| 检查 | 期望 |
|---|---|
| `--schema` 输出 | 与本文 32 键逐字一致（渲染器从派生契约读取，不内嵌常量表） |
| 必填完整性 | 13 键任一缺失/空 → stderr `WARN` 列键名 |
| 类型 | 非 string 值 → 拒绝，`RC=2` |
| `schema_version` | 非 `pc-ui/1.0` → 拒绝 |
| 残留占位符 | 去 HTML 注释后 `{{[A-Z0-9_]+}}` 零命中 |
| 输出确定性 | 同一 data + 同一 template 两次渲染字节相同 |
| **`content_form` 前置校验**（M-11） | 格位/兜底/诊断/风险的形态违反 → `RC=2` 拒绝渲染；合规数据 → 放行 |
| HTML 转义 | 纯文本字段 5 类危险字符全实体化（A7） |
| **列数不变式**（M-09） | 三档 `grid-template-columns` 均为「80px + 3×1fr」 |
| **无第 4 列残留**（M-09） | 模板无第 4 列 DOM；契约无 `C_*4`/`COL_4`/`COL_4_VISIBLE` 键（**已删除，非 reserved**） |
| **size↔行数映射**（M-09） | 6→2 行、9→3 行、12→4 行；D 行仅 12 档可见 |
| **主备集合**（M-09） | 主＝列 2 全列（长度＝行数）；备＝列 1＋列 3（长度＝2×行数）；主备合计＝格数 |

## 八、隔离声明（与形态②）

`gfig-ui/2.0` 的字段集（`schema_version` 保留字除外）、数据形状（3 主 + 6 备 = 9 张全屏卡）、交互（上下/左右滑动 + 复制）、运行时（`normalize()` + swiper）与本文**完全不同**。两契约共享 `schema_version` 作为协议保留字，但取值不同（`pc-ui/1.0` vs `gfig-ui/2.0`），MUST NOT 互相映射。本文 32 键沿用基准 UI 逆向所得的旧键名，属**刻意保留结构命名**，不构成与旧契约的混用。

## 九、引用关系

- 上位决策：`docs/decisions/ADR-002-pc-skill-asset-placement.md` §补充条款（D6 留壳换芯、契约换版）。
- **增补规格（M-09）**：`docs/design/pc-ui-primary-scheme.md`（主位与方案组规格：3 列 × N 行、轴向定向 R1–R3、量化三档、主备语义、生成范围）。
- 下位派生物：`~/.workbuddy/skills/foggy-requirement-disambiguator/contract.json`（键集合 MUST 与本文一致）。
- 结构参考：`tests/fixtures/` 6 份 HTML（不入运行时链路）。
- 判据来源：`_archive/20261110-gficp-grid-retired/SKILL.md`（旧版量化判据与「9±3」原话）、`20260328024359/_quarantine/gficp-engine-refined.md`（形态判据原文）。
- 验收：`tests/verify_pc_ui.py`（A1–A7 ＋ M-09 增补断言）、`tests/evidence-a1-a7.md`（明细）。
- 已取代：`_archive/20261110-pc-grid-v070/`（`pc-grid/1.0` 规格与 12 键切片资产）。
- 同类互引：`docs/design/miniprogram-ui-spec.md` §1.9、`docs/INDEX.md`（K2）。
