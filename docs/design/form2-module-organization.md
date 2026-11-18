---
title: 形态②模块组织与边界（T2）
id: fig-form2-module-organization
type: design
asset_class: doc
domain: architecture
status: active
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-18
tags: [T2, 模块组织, 依赖DAG, 运行流程, 数据流, 失败边界, D1收口]
---

# 形态②模块组织与边界（T2）

> **结论前置**：本文件只做 T2——**模块清册、依赖 DAG、运行流程、数据流、共享契约、失败边界**，不做 T3 的逐模块接口／数据结构／错误语义／验收，也不写实现。T2 四项放行判据自检 4/4：依赖无环、每模块挂到层／职责／真值源、数据流覆盖 UI→`normalize()`→数据源→本地云函数→返回、失败边界有 owner。**T3 启动前必须先过 D1 收口闸（见 §7）；D1 未收口，T3 不启动。**

## 一、范围与输入

| 项 | 内容 |
|---|---|
| 范围 | 逻辑模块、依赖方向、运行与数据流、共享契约、失败边界、T2 需定清的边界问题、D1 收口闸。 |
| 非范围 | 物理目录与文件名（T3）；接口签名与数据结构（T3）；错误码与文案（T3）；实现、测试、上传（S4–S6）；PC 契约换版执行（D1 闸，不在本文件执行）。 |
| 输入 | T1 `form2-runtime-architecture.md`；`form2-ui-implementation-plan.md` v2.x；`miniprogram-ui-spec.md` §二／§八；`concept-model.md`；现有 `miniprogram/` 代码。 |
| 输出 | 本文件；T3 只从本文件派生，不再自行拆模块。 |

## 二、模块清册（逻辑模块，不是目录清单）

| ID | 模块 | 层 | 职责 | 真值源 / 契约 | 依赖 |
|---|---|---|---|---|---|
| **M1** | 页面适配层 | L4 | 持有页面状态（`primaries`／`primaryIndex`／`slotIndex`）、绑定事件、渲染九宫格、复制动作 | 只消费 `gfig-ui/2.0`；不定义字段 | M2、M3、M4、M5 |
| **M2** | 手势裁决 | L3 | 方向锁定、步进、钳制、切主归位；纯函数，无页面状态 | `miniprogram-ui-spec.md` §5；不读契约 | 无 |
| **M3** | 契约归一化 | L3 | 校验 `gfig-ui/2.0`，把扁平 `cells` 整形为 `primaries[3].slots[3]` | 只校验 C1，不定义 C1 | C1（只读） |
| **M4** | 选择出口 | L3 | 读取当前格、可选 sink 注入；只读，不写页面状态 | `gfig-ui/2.0` 单元格字段 | 无（由 M1 调用） |
| **M5** | 数据源适配 | L3 | 统一 `load()`：样例模式 / 本地云函数模式；对 M1 只返回 payload | `gfig-ui/2.0` 返回形状 | M6（非样例模式） |
| **M6** | 生成适配（本地云函数边界） | L3 | 接收 payload／请求，返回 `gfig-ui/2.0`；本地阶段绕过 API 配置、用内置模型 | `gfig-ui/2.0`（不另立契约） | M7 |
| **M7** | AI 提供者适配 | L3 | 包住“本地内置模型 / 云端 API”差异，对 M6 暴露同一接口 | 不定义契约，只做适配 | 无 |
| **M8** | 测试与证据 | L2／测试面 | 模块级、契约负例、SUT 对标、设备侧记录；不进入运行时 | `miniprogram-ui-spec.md` §八 | M2／M3／M5／M6（测试时） |
| **C1** | `gfig-ui/2.0` 契约 | L2 | 载荷字段、形状、必填、主备语义 | `miniprogram-ui-spec.md` §二（唯一 owner） | 无 |

> **C3 订正注（2026-11-19，ben 裁定 D3 直连完整模型 API）**：上表 M6「本地阶段绕过 API 配置、用内置模型」、M7「包住本地内置模型／云端 API 差异」及全文同类表述（L73／L154／L169）均为 **v1.0.0 旧方案历史正文，保留不回改**。现行口径＝**本地直连完整模型 API（用户提供 key，安全注入），测通后再上传**，见 `form2-ui-implementation-plan.md` §9.2.1；两处冲突以该节为准。M6／M7 的模块边界、依赖方向与接口形状不变，仅生成来源口径订正。

> **逻辑模块 vs 物理目录**：上表是逻辑边界；`core/`、`services/`、`pages/index/`、`cloudfunctions/` 等物理落点归 T3 决定。本轮 MUST NOT 移动或新建任何运行时代码。

## 三、依赖 DAG

```text
C1 gfig-ui/2.0 ──(只读)──> M3 normalize
M1 page ──> M2 gesture
M1 page ──> M3 normalize
M1 page ──> M4 selection
M1 page ──> M5 data-source
M5 data-source ──> M6 generate
M6 generate ──> M7 provider
M8 tests ──> M2 / M3 / M5 / M6（仅测试时）
```

| 规则 | 判定 |
|---|---|
| 单向 | 所有边只从“调用方”指向“被调用方”，无反向写回 |
| 无环 | 边集 8 条；`M1→M5→M6→M7`、`M1→M3→C1`、`M1→M2`、`M1→M4` 均不成环 |
| UI 不越层 | M1 MUST NOT 直接调用 M6／M7；只调用 M5 |
| 契约不回写 | M3 只读 C1；C1 不被运行时修改 |
| 运行时不互依 | M1–M8 与 R1 FOGGY 无运行时依赖、无共享模块、无字段互映 |
| 测试不反向 | M8 可依赖运行时模块，运行时 MUST NOT import tests |

## 四、运行流程

```text
onLoad
  → M5.load()
      ├ 样例模式：返回本地 payload
      └ 本地云函数模式：M6.generate() → M7（内置模型）→ 返回 payload
  → M3.normalize(payload)      // 契约不符即抛错，不渲染半成品
  → M1.setData(primaries)      // 页面只持有显示状态
  → 用户手势：M2.start/lock/apply → M1 更新 primaryIndex / slotIndex
  → 复制：M4.getCurrentSelection → wx.setClipboardData(cell.full_input)
```

失败路径：M5／M6／M7／M3 任一失败 → 返回/抛出类型化错误 → M1 不生成内容、不渲染半成品；**禁止静默回退到样例**（仅显式测试模式可注入样例）。

## 五、数据流

| 步 | 输入 | 处理 | 输出 | owner |
|---|---|---|---|---|
| 1 | 样例 / 云函数返回 | M5 选择数据源 | `gfig-ui/2.0` payload | M5 |
| 2 | payload | M6 生成适配 | 同契约 payload | M6 |
| 3 | payload | M3 校验＋整形 | `primaries[3].slots[3]` | M3 |
| 4 | primaries | M1 `setData` | 页面状态 | M1 |
| 5 | 手势 | M2 裁决 | `primaryIndex`／`slotIndex` | M2 |
| 6 | 当前格 | M4 读取 | `cell.full_input` → 剪贴板 | M4 |

- 数据只向前流：M5→M6→M3→M1，M1 不回写 M5／M6；M2 只改索引，不改内容；M4 只读。
- 本地与云端返回 MUST 同为 `gfig-ui/2.0`；M6／M7 是适配器，不是第二契约 owner。
- 页面不持有第二份 `cells`；整形结果只存在 M1 的 `primaries`。

## 六、共享契约与禁止共享

| 项 | 允许 | 禁止 |
|---|---|---|
| 契约 | 仅 C1 `gfig-ui/2.0` | PC 端契约字段、`pc-ui/*`、PC 模板／`render.py` |
| 状态 | M1 页面状态；M5 数据源选择；M6／M7 请求级状态 | 跨模块全局可变单例；M2／M3／M4 持有页面状态 |
| 模块 | M8 测试依赖运行时 | R1 FOGGY 与 M1–M8 共享运行时模块 |
| 数据 | 同契约 payload | 云函数另立字段；UI 直接调远程 API；PC 字段映射 |

## 七、D1 契约漂移收口闸（T3 前）

### 7.1 事实

**收口前现状（历史，2026-11-18 前）**：仓内规格 `pc-ui-contract.md` 为 `pc-ui/1.0`／32 键且自称唯一真值源；运行时 `contract.json` 为 `pc-ui/2.0`／33 键（含 `FALLBACK_OPTIONS`）且自称运行时真源；`verify_pc_ui.py` 的 U1／U2／U8／U9 按 1.0／32 键判，实跑 `U-FAIL=4`。

**收口后现状（2026-11-18，D1 closed）**：ben 一次裁定选 A（运行时为真源）；四步已执行，结果见 §7.5；T3 入口条件「T2 完成 ＋ D1 closed」已满足，但 T3 本轮**不启动**（另需按 plan §3.2 发令）。

### 7.2 收口路径（推荐 A：运行时为真源）

| 步 | 动作 | owner | 验收 |
|---|---|---|---|
| 1 版本裁决 | 确认 `pc-ui/2.0` 为现行；`pc-ui/1.0` 标 `superseded`（不再作字段依据） | ben（一次人工裁决） | 只有一个 active `schema_version` |
| 2 契约同步 | `pc-ui-contract.md` 升 2.0（33 键、`FALLBACK_OPTIONS`、单格互斥、fail-closed），或新建 2.0 并把 1.0 归档；同步 `ADR-002`／`INSTANCE`／`engine/README`／`concept-model`／`README` 指针 | 机器 | 仓内规格与运行时 33 键逐键一致 |
| 3 验收替换 | `verify_pc_ui.py` U 轨改 2.0（33 键、按档位夹具、U8 不拿 12 格改小档）；R 轨标历史；`tests/INDEX.md` 同步 | 机器 | 2.0 全绿，旧 1.0 判据不再作门禁 |
| 4 证据与索引 | 重生成 `evidence-a1-a7.md` 与产物锚；更新 `docs/INDEX.md` 第 21／23 项；记录 D1 closed | 机器 | 证据可复现；active 文档无 1.0 字段引用 |

### 7.3 收口判据（五项全过才算 closed）

1. 现行 `schema_version` 唯一，为 `pc-ui/2.0`。
2. 契约、模板、`--schema` 三处均 33 键且逐键一致。
3. `verify_pc_ui.py` 2.0 轨 `RC=0`；1.0 轨只作历史，不参与门禁。
4. 指针台账、`docs/INDEX.md`、`tests/INDEX.md` 同步；无 active 1.0 字段引用。
5. 证据重生成可复现；D1 closed 记录落在 `docs/technical-debt.md` 或本 plan。

### 7.4 备选与阻断

| 方案 | 判定 |
|---|---|
| A 运行时为真源（推荐） | 与 V 段“自包含运行时”一致；只需一次换版裁决与机器同步 |
| B 仓内规格为真源 | 需把运行时退回 1.0／32 并重生成产物，与 V 段裁决冲突，不推荐 |
| C 双轨并行 | 违反 T1 真值源矩阵“单 owner”，禁止 |

> **阻断关系**：D1 未 closed 时 T3 MUST NOT 启动（收口前规则，留痕）。D1 已于 2026-11-18 closed（见 §7.5），入口条件满足；T3 仍须按 plan §3.2 显式发令启动，本轮不自动进入。T3 不得基于 `pc-ui/1.0` 设计任何 PC 相关模块；小程序模块不受 D1 字段影响，但 T3 整体以 D1 closed 为入口条件。

### 7.5 收口执行记录（2026-11-18）

- **裁决**：ben 确认方案 A（运行时 `pc-ui/2.0` 为真源）；`pc-ui/1.0` 标 `superseded`。选 A 理由：与 V 段「自包含运行时」一致；B 需把运行时退回 1.0 并重生成产物、与 V 段裁决冲突；C 双轨违反 T1 单 owner。
- **Step 2 实施方式**：`pc-ui-contract.md` 就地升 `v2.0.0`（保留唯一文件名与全部指针；新建 2.0＋归档 1.0 会牵动 K2 计数与多处指针，代价高、风险大），正文真源归属改为运行时、键集 32→33、补 `FALLBACK_OPTIONS`／`cell_options`／`fallback_options`／fail-closed；同步 README／INSTANCE／engine README／ADR-002／concept-model／miniprogram-ui-spec／asset-pointer-inventory／T1 的现行口径（历史正文不回改，加订正注）。
- **Step 3／4 结果**：见 `tests/verify_pc_ui.py`（2.0 轨 U1–U14，`U-FAIL=0 RC=0`）、`tests/evidence-a1-a7.md`；五项判据逐条核对与 D1 closed 记录在 plan §八（见 plan v2.3.0）。
- **边界**：未改仓外 Skill 任何文件（只读取证）；未改 `miniprogram/` 代码；未启动 T3／S4–S6；未提交。

## 八、失败边界

| 失败点 | 责任模块 | 行为 | 禁止 |
|---|---|---|---|
| 数据源超时／不可用 | M5 | 返回类型化错误；M1 不渲染 | 静默回退样例（仅显式测试模式允许） |
| 云函数／生成失败 | M6 | 返回类型化错误；不产出半套 9 卡 | 用空卡补位、伪造内容 |
| 内置模型／API 不可用 | M7 | 返回类型化错误，交由 M6 上抛 | 在 M7 内静默换源 |
| 契约不符 | M3 | 抛 `SCHEMA_VERSION_MISMATCH` 等错误；M1 不 `setData` | 容错放行、局部渲染 |
| 手势越界 | M2 | 钳制到 0..2／0..primaryCount-1 | 回绕、越界写 |
| 当前格为空 | M4 | 返回 `null`；复制 no-op | 复制空串或旧值 |
| 未知异常 | M1 | 保留现场、不生成内容、记录日志 | 用样例冒充结果 |
| 测试失败 | M8 | fail-loud，保留现场 | 静默跳过、以 PC 脚本代判 |

## 九、T2 需解决的具体边界问题

| # | 边界问题 | T2 决定 | 留给 T3 |
|---|---|---|---|
| B1 | `gfig-ui/2.0` 由规格还是运行时持有？ | 规格持有（C1）；M3 只校验，不定义字段 | 校验错误码与文案 |
| B2 | 逻辑模块与物理目录如何分？ | 逻辑分 M1–M8＋C1；物理落点 T3 定，本轮不移动文件 | 目录、文件名、构建配置 |
| B3 | UI 能否直接调云函数？ | 不能；M1 只调 M5，M5 决定样例／生成 | `load()` 签名与超时 |
| B4 | 生成与校验是否重复？ | 不重复；M6 生成、M3 校验；M6 不复制 schema | 生成请求结构与错误码 |
| B5 | 本地内置模型与云端 API 如何切换？ | M7 适配；本地绕过 API 配置；云端 S6 后补测 | provider 接口与配置键 |
| B6 | 失败由谁负责？ | 按 §8 表；M1 不生成内容，不静默回退 | 错误对象、页面表现 |
| B7 | 测试对象如何分？ | 模块级／PC 旧新／小程序实例三分；不互相代判 | 测试夹具与证据格式 |
| B8 | 本地与云端边界？ | 同 `gfig-ui/2.0`；上传属 S6，本地无远程调用 | 上传清单与回滚 |
| B9 | FOGGY 与小程序能否共享运行时？ | 不共享；仅设计时共享协议与判据 | 无 |
| B10 | T2 与 T3 的分界？ | T2 只到模块/依赖/流程/数据流/失败 owner | 接口、数据结构、错误语义、验收 |
| B11 | D1 是否属于 T2？ | 不属于；T2 只定义 §7 收口闸，执行归 D1 闸 | 无 |
| B12 | 选择出口 sink 是否接线？ | T2 保留为可选接缝；不接 UI | 是否作为下游入口由 T3 定，且不得违反“无下一步按钮” |

## 十、T2 放行判据自检

| 判据 | 证据 | 结论 |
|---|---|---|
| 依赖无环 | §三 边集 8 条；无反向边 | PASS |
| 每模块挂层／职责／真值源 | §二 表 9 行（M1–M8＋C1） | PASS |
| 数据流覆盖 UI→`normalize()`→数据源→本地云函数→返回 | §四 流程＋§五 六步数据流 | PASS |
| 失败边界有 owner | §八 8 行失败点均有责任模块与禁止项 | PASS |

> 4/4 PASS；T2 可完成。T3 的入口不是 T2 完成，而是 **T2 完成 ＋ D1 closed**。

## 十一、与其它载体的关系

| 载体 | 关系 |
|---|---|
| T1 `form2-runtime-architecture.md` | 上游；本文件只从 T1 派生，不复制其分层与矩阵 |
| `miniprogram-ui-spec.md` | C1 字段与 REQ 的唯一 owner；本文件只引用 |
| `form2-ui-implementation-plan.md` | 执行流程；T2 完成后回写状态，Plan 持本文件指针 |
| `pc-ui-contract.md` | D1 对象；本文件不设计 PC 模块、不改其字段 |
| `tests/verify_form2_ui.py` | M8 的现有执行器；T3 前不新增实现 |
| `technical-debt.md` | D1 closed 记录落点之一；本文件不重复登记债务 |

## 十二、修订记录

| 版本 | 日期 | 变更 |
|---|---|---|
| 1.0.0 | 2026-11-18 | T2 首版：M1–M8＋C1 模块清册、8 条边 DAG、运行与数据流、共享契约、8 类失败边界、B1–B12 边界问题、D1 四步收口闸与五项判据；T2 自检 4/4 PASS。**未执行 D1，未进入 T3，未改运行时代码。** |