# C5 沉淀评估 — Item C（案例库沉淀 · ext-benchmark-fix/references/cases.md）

> 评估对象：pfa-framework-benchmark.md §五 item C
> 「本检索作为 ext-benchmark-fix/references/cases.md 的 Case 2（狗食实证：带本地实体的完整检索 + 三维度 + 生态盲区），验证技能在"真实项目"场景的可用性。」
> 评估框架：task-closure 技能 C5 沉淀门禁（价值驱动，非默认行为）
> 评估日期：2026-07-15

---

## C5.0 沉淀价值门禁

| 价值项（满足任一即沉淀） | 命中 | 说明 |
|---|---|---|
| 可抽象为强制规则 / Skill | — | C 是案例条目，非规则/Skill |
| 可提炼为去具体化原则 / 模式 | 部分 | 案例具体，但其「复用提示/反模式」可抽象 |
| **构成有价值的案例库条目（非一次性）** | ✅ **强命中** | PFA 检索是技能第 2 次狗食（Case 1=GFICP），带本地实体 + 全三维 + 生态盲区，是可复用的实证模板 |
| 跨会话有用的长期事实 / 偏好 / 约定 | 部分 | 技能狗食实证属跨会话资产 |
| PFA 实例化回馈 | — | C 是技能资产沉积；PFA 实例化回馈已由 A/B（v1.7.0 + ADR-005）完成，C 不重复触发 5.7 |

**不沉淀判定（满足任一即不沉淀）**：

| 不沉淀项 | 命中 | 说明 |
|---|---|---|
| 纯一次性操作 | ❌ | 狗食模式可复用（GFICP→PFA 形成序列） |
| 仅当前项目临时状态 | ❌ | 落点为技能资产，跨项目有效 |
| 与已有沉淀重复 | ❌ | 现有仅 Case 1(GFICP)，无 PFA 案例；与 §四 方法原则分层不重叠 |
| 为"显得完整"而补 | ❌ | 有真实狗食验证价值 |

**门禁结论：✅ PASS → 建议沉淀（P1 案例）**

---

## 质量自检三项（门禁通过后）

| # | 检查项 | 判定 | 动作 |
|---|--------|------|------|
| 1 | 可复用性 | ✅ | 提供"对本地真实实体跑完整技能方法论"的可复用模板，作为案例沉淀(P1)恰当 |
| 2 | 去具体化 | ✅（案例允许具体） | Case 条目可含 PFA 具体名/路径作实证主体；但「复用提示/反模式」须抽象为通用教训，不绑定 PFA |
| 3 | 去重 | ✅ | 无 PFA 案例；与 §四 抽象原则分层（案例=具体实例，原则=去具体化），不重复；Case 2 新增实证价值见下 |

**Case 2 相对 §四 / Case 1 的新增实证价值（去重关键）**：
- **铁律②的正向闭环**：Case 1(GFICP) 是"无 twin→下钻分解"的反向示范；Case 2(PFA) 是"有 rich twin→正确不下钻"的正向示范，二者拼成 fallback 规则的完整 before/after。
- **生态盲区具体实例**：CMMI/SAFe 作为"PFA 越界时二次开发生态"的实证数据点（Case 1 未触及）。
- **本地实体狗食模式**：本次标的为 `C:\Users\ben\.workbuddy\pfa` 真实路径（非纯概念），验证"先读本地实体→逆向原生词"流程在真实仓库可行。

---

## 5.1 沉淀优先级与目标

- **优先级**：P1（案例库条目）
- **目标接口**：`ext-benchmark-fix/references/cases.md` → 追加 **Case 2**（非新建文件、非覆盖 Case 1，遵循案例库"逐条追加"约定）
- 说明：技能设计将案例库内置于 skill 的 `references/`，比通用 `~/.workbuddy/cases/` 更契合"技能自带狗食实证"的归属。

## 5.2 交叉索引（孤岛检查）

| 检查 | 结果 |
|---|---|
| 索引到共享空间 | ✅ SKILL.md 第 48 行已声明 `references/cases.md` 为正向积累载体 |
| 孤岛检查（≥2 引用） | ✅ SKILL.md + 本报告 §五 item C 双引用 → 非孤岛 |

## 5.7 PFA 实例化回馈检查

- 本次 C 的沉积目标是**技能资产**（cases.md），非 PFA 框架本体。
- PFA 实例化回馈已在 A/B 落地时完成（v1.7.0 + ADR-005 + CHANGELOG），C 不重复触发 5.7。
- 结论：5.7 已由前置 A/B 满足，C 自身无需再回馈 PFA。

---

## C4 结构化报告（闭环状态）

- **结果状态**：✅ C5 门禁 PASS（建议沉淀）；⏳ 实际写入 cases.md 待授权（评估≠修改）
- **关键动作**：套用 task-closure C5 对 item C 做价值门禁 + 质量自检 + 交叉索引验证
- **未完成/遗留**：cases.md 的 Case 2 文本尚未写入（需显式授权）
- **异常说明**：无

---

## 提议的 Case 2 草稿（待授权后写入）

```markdown
### Case 2 — PFA 软件开发流程框架（2026-07-15）

**项目诉求（逆向提取）**：成熟 process framework（L0 元模型 + L1 阶段门禁 + L2 裁剪 + L3 实例化 + L4 演进治理），面向 VSE+Agent；独特合成=接缝完整性 + 盲区 5 项 + 实例化单向绑定 + 三分离。

**框架级检索（无 twin→不下钻，守铁律②）**：

| # | 原生词 query 轴 | 命中 twin | 维度 |
|---|---|---|---|
| Q1 | process framework metamodel + phase-gate + VSE | SPEM 2.0 / OPF / Stage-Gate / ISO 29110 | ①存在 |
| Q2 | tailoring + instance-binding + maturity governance | SEI Process Tailoring / CMMI | ①存在 |
| Q3 | component seam integrity / assembly spec | SCA 接口-实现-协议解耦 / 规范驱动开发 | ③更优解法 |
| Q4 | blind-spot diagnosis / method→practice feedback | Blind Spot Framework / ISTQB / IDEAL | ①存在 |
| Q5 | human-agent collaboration process framework role-gate | ADLC / Human-Agent Trust Guardrails | ③更优解法 |

**沉淀结论**：
- ①存在性：框架级 twin 丰富（SPEM/29110/CMMI/ADLC/SCA）→ 最强印证，不废弃。
- ②更优替代：PFA 特定合成无严格框架级替代（ADLC 仅为组件级 lineage，非完整框架）。
- ③更优解法：浮出 3 处可采纳参考（ADLC 自主度分级 / SCA 接口解耦 / CMMI V2.0 VSM）→ 已落地 PFA v1.7.0（A/B 项）。

**生态盲区实证**：CMMI/SAFe（ISACA 认证生态）= PFA 越界时的二次开发生态，非从零扩 PFA；SCA/规范驱动=接缝范式借鉴源。

**复用提示**：
- 检索"框架级项目"时先跑框架级检索式，确认 twin 丰富即停（不下钻）——避免对"有 twin 的成熟框架"误用组件分解。
- 带本地实体的任务：先 Read 本地文件理解标的，再逆转为原生词，杜绝完整项目词自指。

**反模式**：
- 对"有丰富框架级 twin"的成熟框架仍下钻组件分解 → 浪费且可能漏掉框架级更优。
- PFA 自身"越界"时不走 CMMI/SAFe 生态二次开发，而从零拉伸 PFA → 违反生态盲区纪律。
```

---

## 裁决建议

**C5 评估结论：✅ PASS — 建议将 item C 沉淀为 `ext-benchmark-fix/references/cases.md` 的 Case 2（P1）。**

实际写入需用户显式授权（评估≠修改纪律）；授权后按上列草稿追加，不改 Case 1、不覆盖 §四。
