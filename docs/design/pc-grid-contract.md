---
title: PC 端九宫格占位符契约 pc-grid/1.0（最小规格）
id: fig-pc-grid-contract
type: spec
asset_class: doc
domain: ui-design
status: active
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-10
tags: [PC端, 占位符契约, 数据模型, 三向无交叉, 形态①]
---

# PC 端九宫格占位符契约 `pc-grid/1.0`

> **结论前置**：本文是形态① **数据模型层的唯一规格真值源**，定义 `pc-grid/1.0` 的占位符键集合、类型、必填、样例、校验口径与**三向无交叉白名单**。运行时资产位置由 `docs/decisions/ADR-002-pc-skill-asset-placement.md` 裁定；仓内 `tests/fixtures/pc-grid/` 只持派生的测试夹具，MUST NOT 被当作第二份真值源。`gfig-ui/2.0`（形态②）与本文是**两套并行契约，MUST NOT 混用**。

## 一、命名空间与保留字

- 占位符语法沿用机制壳的 `{{KEY}}`，键集合统一前缀 **`PCG_`**（PC Grid），与旧资产任何键名不重叠。
- JSON 顶层保留字 `schema_version`，值固定 **`pc-grid/1.0`**。该键是**跨契约协议级保留字**（`gfig-ui/2.0` 也使用），不是业务字段：值域不同、语义不同，MUST NOT 互相映射或复用对方字段定义。它是三向无交叉判据中**唯一显式豁免项**，登记于 §四。
- 除 `schema_version` 外，PC 契约任何业务键 MUST NOT 出现在三套旧字段集合中。

## 二、占位符字段表（12 键，全部必填）

| 键 | 类型 | 约束 |
|---|---|---|
| `PCG_SCHEMA_VERSION` | string | 固定 `pc-grid/1.0`；与 JSON `schema_version` 同值 |
| `PCG_TITLE` | string | 页面标题，纯文本，非空 |
| `PCG_UPDATED_AT` | string | ISO 8601 日期时间；由数据提供，MUST NOT 由渲染器注入当前时间（保证输出确定性） |
| `PCG_CELL_1` … `PCG_CELL_9` | string | 9 张完整输入卡全文；**完整、可直接使用的输入**，MUST NOT 为摘要、关键词、截断文本或占位符；纯文本 |

- 键总数固定 12（3 元信息 + 9 格）。新增键 MUST 先修订本文并同步 `render_pc_grid.py` 的 `SCHEMA` 与 `tests/verify_pc_grid.py` 的断言清单。
- 值 MUST 为**纯文本**：不允许 HTML 片段、`<script>`、`on*` 属性或 Markdown 表格（旧 `GUIDE_TABLE` / `RISK_TEXT` 的富文本形态随旧契约退役）。
- 模板 MUST NOT 承载旧 5 区块（输入诊断 / 决策建议 / 兜底自答 / 误读风险 / 模糊度徽章）。本契约只有九宫格。

## 三、最小数据样例

```json
{
  "schema_version": "pc-grid/1.0",
  "PCG_SCHEMA_VERSION": "pc-grid/1.0",
  "PCG_TITLE": "模糊输入澄清 · 九宫格",
  "PCG_UPDATED_AT": "2026-11-10T18:30:00+08:00",
  "PCG_CELL_1": "帮我做个高效的用户系统，目标是从零搭建账号与权限体系……",
  "PCG_CELL_2": "帮我做个高效的用户系统，重点在响应速度……",
  "PCG_CELL_3": "帮我做个高效的用户系统，重点在多租户隔离……",
  "PCG_CELL_4": "帮我写一份周报生成器需求，需覆盖……",
  "PCG_CELL_5": "帮我做个高效的用户系统，优先保证数据一致性……",
  "PCG_CELL_6": "帮我做个高效的用户系统，优先低成本运维……",
  "PCG_CELL_7": "帮我把这段需求拆成可验收的任务清单……",
  "PCG_CELL_8": "帮我评估自研与采购账号体系的取舍……",
  "PCG_CELL_9": "帮我给出灰度上线与回滚口径……"
}
```

> 完整可执行样例：`tests/fixtures/pc-grid/data-a.json` 与 `data-b.json`；两者**仅 `PCG_CELL_5` 取值不同**，用于证明「同一模板换数据 → 输出随之改变」。

## 四、三向无交叉白名单（可机检）

定义禁止集合：

| 集合 | 来源 | 内容 |
|---|---|---|
| **S1 · `gfig-ui/2.0`** | `miniprogram-ui-spec.md` §2.1 | `schema_version`(豁免), `raw_input`, `generated_at`, `grid`, `grid.primary_count`, `grid.slots`, `cells`, `cells[].id`, `primary_index`, `slot`, `slot_index`, `is_primary`, `label`, `full_input`, `content_kind` |
| **S2 · 旧 38 键** | `render.py` 的 `SCHEMA` | `RAW_INPUT`, `UPDATED_AT`, `FUZZY_LEVEL`, `FUZZY_CLASS`, `GRID_SIZE_CLASS`, `DIAGNOSIS_TEXT`, `ROW_A..D`, `COL_1..4`, `COL_4_VISIBLE`, `C_A1..C_D4`, `DEFAULT_CELL`, `GUIDE_TITLE`, `GUIDE_TABLE`, `FALLBACK_TITLE`, `FALLBACK_TEXT`, `RISK_TITLE`, `RISK_TEXT` |
| **S3 · 旧 30 键** | `tests/fixtures/gficp-dashiju-vars.json` | 为 S2 的真子集（少 `ROW_D` / `COL_4` / `C_*4` / `C_D1–4`） |

**判据（PC-ISO）**：记 `K` = 本契约全部占位符键（`PCG_*`），记 `F` = 本契约 JSON 业务字段名（除 `schema_version`）。MUST 同时满足：

1. `K ∩ (S2 ∪ S3) = ∅`（占位符键与旧两套渲染键零交叉）；
2. `K ∩ S1 = ∅`（占位符键与小程序契约零交叉）；
3. `F ∩ (S1 ∪ S2 ∪ S3) = ∅`（业务字段名零交叉）；
4. 唯一豁免 `schema_version`：其值 `pc-grid/1.0` MUST NOT 等于 `gfig-ui/2.0`；
5. 命名空间前缀检查：`K` 中每个键 MUST 以 `PCG_` 开头。

> 理由：三套键名历史上曾发生指针错指／字段混用事件；前缀命名空间是成本最低、可静态检查的隔离手段，优于事后人工核对。校验实现见 `tests/verify_pc_grid.py` 的断言 `V03/V04/V05`。

## 五、校验器口径

| 检查 | 触发 | 期望行为 |
|---|---|---|
| 必填完整性 | 12 键任一缺失或空串 | stderr `WARN` 列出缺失键，渲染继续但不标记为通过 |
| 类型 | 任一值非 string | 拒绝，`RC=2` |
| `schema_version` | 值不是 `pc-grid/1.0` | 拒绝，`RC=2` |
| 残留占位符 | 去 HTML 注释后仍命中 `{{[A-Z0-9_]+}}` | stderr `WARN` 列出残留键；产物判为不合格 |
| 输出确定性 | 同一 data + 同一 template 重复渲染 | 两次输出字节相同 |
| HTML 转义 | 值含 `<` `>` `&` `"` `'` | 输出中 MUST 为转义实体，MUST NOT 出现裸 `<script>` |

## 六、渲染契约（形态① 机制壳）

- 渲染器 = `render.py` **通用机制的派生实现**：CLI（`--data` / `--template` / `--output` / `--schema`）、stdin、`{{KEY}}` 替换、漏填告警、残留扫描、输出目录自动创建。
- **MUST NOT 继承** GFICP 专有常量：`SCHEMA` 38 键与 `GRID_SIZE_CLASS` 9/12 → `COL_4_VISIBLE` 显隐规则，两者随旧契约一并退役（对齐 `miniprogram-ui-spec.md` §1.8.1 的两项专有常量判定）。
- **MUST 新增** `html.escape` 转义（旧渲染器为纯字符串替换，用户原始输入进 HTML 存在注入风险）。
- 模板 MUST 只放结构与活占位符，MUST NOT 含成品内容；A2 判据的「成品文本零命中」以 `tests/fixtures/` 下 6 份硬编码 HTML 为逐字比对基线。
- 旧 `render.py` 保持原文件不动（可回滚副本），SHA-256 登记于 `tests/INDEX.md`。

## 七、引用关系

- 上位决策：`docs/decisions/ADR-002-pc-skill-asset-placement.md`（落点、三层关系、D6 残余）。
- 上位规格：`docs/design/miniprogram-ui-spec.md` §1.9（四层解耦，架构唯一真源）、§2.1（形态② 契约，仅作隔离对照）。
- 派生资产：`tests/fixtures/pc-grid/`（最小模板、两份数据、机制壳夹具、golden 产物）、`tests/verify_pc_grid.py`（19 项断言）、`tests/INDEX.md`（台账）。
- 同类互引：`docs/design/asset-pointer-inventory.md`（指针台账）、`docs/INDEX.md`（K2）。
