---
title: ADR-002 · 形态① 四层资产落点与可复现验证夹具
id: fig-adr-002-pc-skill-asset-placement
type: decision
asset_class: doc
domain: asset-governance
status: accepted
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-10
tags: [ADR, 真值源, 四层解耦, 垂直切片, 形态①, D6]
---

# ADR-002 · 形态① 四层资产落点与可复现验证夹具

> **结论前置（2026-11-10，ben 发令）**：形态① 的**四层运行时资产落在技能目录域**，本仓不承载引擎实现。本仓持有三类非运行时资产：① **规格真值源** `docs/design/pc-grid-contract.md`；② **可复现测试夹具** `tests/`；③ **决策与指针**（本 ADR、`engine/README.md`、`docs/design/asset-pointer-inventory.md`）。D-B 改为 P1/P2 优先级，D-C 新写模板，D-D 验证资产入 `tests/`。**D6（留壳/退壳）仍待 ben 裁定**，本 ADR 不预设具体技能目录路径；裁定后以「补充条款」登记具体落点，不重开 ADR。

## 一、背景与待解冲突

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

### D6 残余依赖（本 ADR 不裁定）

- 留壳换芯（沿用 `gficp-grid` 身份）／退壳换芯（新技能身份）仍待 ben 一句口径。
- 本 ADR 固定的「技能目录域 + 规格/实现/夹具三层关系」对两条路线**均成立**；D6 裁定后仅需一条补充条款登记具体路径，并据 `docs/design/asset-pointer-inventory.md` 执行指针改指或换版标注，不重开 ADR、不阻塞 P1 垂直切片。
- 路线 2 的退役动作仍须另立 ADR，含归档方式 / 兼容指针 / 观察期 / 回滚口径四项（对齐平台既有退役先例）。

## 三、后果与风险

| 类型 | 内容 |
|---|---|
| 收益 | 不触碰 `engine/` 硬约束；不写仓外即可拿到「改数据改变页面」硬证据；第三方零依赖复跑；① 与 D6 解耦、可立即推进 |
| 代价 | 仓内多一份机制壳夹具（派生物），需一致性锚持续维护；规格与运行时 schema 存在派生同步义务 |
| 风险 | 夹具与技能目录真值源行为漂移 → 由一致性锚断言 + 每次契约变更同步夹具缓解 |
| 风险 | D6 长期未裁定 → 运行时资产始终无落盘实体 → 补充条款登记路径前，MUST NOT 提前把指针改成悬空目标 |
| 回滚 | 旧 `render.py`／`template.html` 本轮未改动；仓内新增文件可整目录回退；本 ADR 可标 `superseded` |

## 四、引用关系

- 上位：`docs/design/miniprogram-ui-spec.md` §1.9（四层解耦，唯一真源）、`engine/README.md`（真值源指针）、`CONTRIBUTING.md`（Gate 归人类）。
- 下位：`docs/design/pc-grid-contract.md`（规格真值源）、`docs/design/asset-pointer-inventory.md`（指针台账）、`tests/INDEX.md`（验证资产台账）。
- 同类互引：`docs/decisions/ADR-001-license-posture.md`（决策档格式）。
