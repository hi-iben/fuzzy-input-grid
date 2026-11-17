---
title: 重构段 B 执行记录（自建九模块 ＋ 基座）
id: fuzzy-input-grid-refactor-stage-b-record
type: report
asset_class: doc
domain: asset-governance
status: active
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-17
tags: [执行记录, 段B, 自建模块, 判据可执行化, 零依赖]
---

# 重构段 B 执行记录（2026-11-17）

- 依据：`docs/design/refactor-plan-20261117.md` 段 B，完成判据为「`scripts/` 九模块 ＋ 基座，每模块自带判据全绿」。
- 判据来源：该件「B 类：参考自建」表中 B0–B9 那一列的一句话判据，**不是**外部参考源的用例。
- 前置：段 A 已闭环，见 `docs/audit/refactor-stage-a-record-20261117.md`。

## 1. 入口裁决第 1 项（环境）本轮才真正成立

段 A 全程 stdlib-only，未触发依赖需求，故环境裁决只是「待验」。本轮先把它验掉：

| 项 | 结果 |
|---|---|
| 独立 venv（源树之外） | `~/.workbuddy/venvs/foggy-refactor`（Windows 侧用户目录下，不在任何源树、不在 Skill 目录内） |
| 四包可装 | `pip` RC=0：pydantic 2.14.3 ／ pytest 9.2.0 ／ pyyaml 6.0.3 ／ pytest-asyncio 同批安装成功 |
| 结论 | 裁决第 1 项「可建 venv、四包可装」成立；L1 组的 Mock 注入能力见 B4 的 `model` 形参（可注入假替身） |

**但自建模块本身仍不引入这四包**：运行时零依赖是技能的自述属性，不能为「装得上」而改成「必须装」。

## 2. 动作清单

| # | 动作 | 结果 |
|---:|---|---|
| 1 | 落 `scripts/` 十项 | B0（`models.py`、`config.py`）＋ B1 `anaphora.py` ／ B2 `quantify.py` ／ B3 `external_fact.py` ／ B4 `route.py` ／ B5 `evidence.py` ／ B6 `constraints.py` ／ B7 `slots.py` ／ B8 `degrade.py` ／ B9 `machinecheck.py` |
| 2 | 判据可执行化 | 新建 `scripts/selftest.py`：十项逐项正例 ＋ 反例 ＋ 边界；另建 `__init__.py` 使其可作为包导入（技能目录名带连字符，不能当包名，故以 `scripts` 子包导入） |
| 3 | 接入既有自检 | `verify.py` 增加 S17：`scripts/` 齐备 ＋ `selftest` 报 10/10 ＋ 模块零第三方依赖（扫 `import` 语句） |
| 4 | 技能说明同步 | `SKILL.md` 升 2.1.0，新增「自建模块」节（能力表 ＋ 与 Step 0–3 的挂接 ＋ 一条硬规矩）；`README.md` 升 2.1.0，补 `scripts/` 说明与运行方式 |

## 3. 判据对照（十项，逐条可判）

| ID | 判据 | 断言要点（正例 → 反例／边界） | 结果 |
|---|---|---|---|
| B0 | 非法字段被拒、缺省值可枚举、配置加载失败即报错 | 缺省表与必填表可机读 → 未知键／类型不符／越枚举／越界／bool 冒充 int／必填缺失 6 类全拒；配置缺文件／非 JSON／字段非法 3 类全抛 `ConfigError` | PASS |
| B1 | 给定含代词输入 ＋ 关键事实 → 解析出指代对象并给 0–1 置信度与证据来源 | 「它」跨轮取最新 → 指 f2、0.9、`rule=latest_turn`、`source=key_fact`；「她」按性别筛；「前者」按出现顺序；同轮并列 → `ambiguous` 0.5；空事实 → `unresolved` 0.0 | PASS |
| B2 | 同一形容词不同基线／画像给不同数值策略且能解释规则 | 「快」human 800ms ／ machine 50ms，`rule_id` 不同；画像系数生效且写进 `rationale`；未知形容词 → `unresolved` 并列出已知词表 | PASS |
| B3 | 无观测不编造，有观测给回溯链 | 空观测 → `unresolved`、`value=None`、`fabricated=False`；两条观测取最新并把旧的记 `superseded`；回溯链固定三步；与期望值不符标 `contradicted` | PASS |
| B4 | 三档可判，五因子任一不满足即降级 | 0.9／0.7／0.4 → accept／degrade／escalate；五因子逐个置 False 各自压到 degrade 并点名；`escalate` 文案明确「不向用户提问」；三层瀑布 rule → pattern → model，全落空 `fell_through` | PASS |
| B5 | provisional→verified 可升，verified→provisional 拒降 | 升级追加 history 且不改原记录；降级抛 `EvidenceDowngradeError`；同级重设允许 | PASS |
| B6 | 硬冲突即拒，软冲突只记 | 硬越界 → `reject` 且记实际值；仅软冲突 → `accept` 且进 `soft_notes` | PASS |
| B7 | 取最新、累积不丢、冲突可检 | 两轮同槽 → 取第 2 轮；history 两条都在；正常演进不误判；同轮双值 → `conflicts` 命中 | PASS |
| B8 | 超限不提问，给 best guess ＋ 披露假设 | `asked=0`、`over_limit=True`；hint／default／none 三种依据各自标注；无依据进 `blocking` 且 `guess=None`（不编造）；返回值断言不含 `question` 键 | PASS |
| B9 | 两次运行逐字节一致；RC 三分 | 规范化字节 ＋ sha256 双跑一致；漂移生产者 → 不一致 RC=1；异常 → RC=2；CLI 四种入参组合 0／1／2 全覆盖 | PASS |

合计：`python scripts/selftest.py` → **10/10 PASS，RC=0**；`python verify.py` → **17/17 PASS，RC=0**（新增 S17）。

## 4. 过程中修掉的两个真缺陷（不是措辞问题）

1. **B1 把「取最新」误判成歧义**：首版只要候选池 ≥2 就报 `ambiguous`，于是「登录页改完后它要能导出」明明有明确的最新事实却拿不到结论。改为「只有最新轮次并列才算歧义」：单一最新轮 → `resolved` 0.9，并列 → `ambiguous` 按并列数降档。这条同时修正了置信度语义——置信度反映的是**并列程度**，不是候选总数。
2. **B6 的测试数据自相矛盾**：软约束断言的样本串只有 2 字，阈值 4 字，本来就该通过，于是「软冲突只记不拒」这条判据实际没被验到。换成长串后该条才真正成立。

## 5. 未闭环

1. **段 C 未做**：三层测试（模块级／集成级／端到端）与覆盖对照表尚无。本轮只是把段 B 的判据跑绿，不等于集成与端到端成立。
2. **模块尚未接入产物链路**：`SKILL.md` 写明了挂接位置（Step 0–3 各用哪几项），但「产物里是否真的用上」要由段 C 的端到端对照证明，不是靠这张表宣布。
3. **真实输入 5 条仍未到**：结构正确 ← 已证；实际可用 ← 未证。
4. **MIT 许可原文仍未随件**：与段 A 同一缺口，未变。

## 6. 边界

- 未改动 FIG 源码、契约、夹具；未改动小程序目录；未改动外部源树任何文件。
- 未把参考源任何一行代码搬进来：十项均按判据独立编写，仅共用「能力划分」这一层信息。
- venv 建在用户目录下、源树之外；删除它不影响任何交付物（`scripts/` 不需要它也能跑）。
