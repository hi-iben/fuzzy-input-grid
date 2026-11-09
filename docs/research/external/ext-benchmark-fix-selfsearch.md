# ext-benchmark-fix 自身 · 框架级检索任务（狗食自检索）

> **真值源指针**：本文真值源＝`~/.workbuddy/skills/ext-benchmark-fix/` 技能案例库（Case 2/3）；本仓 `docs/research/external/` 仅存为**历程档案**，MUST NOT 作为该技能或本仓的权威口径。（P3 补注，2026-11-09）

> 按技能自身 `SKILL.md` 指令执行：对 `C:\Users\ben\.workbuddy\skills\ext-benchmark-fix\SKILL.md` 自身执行检索任务。
> 纪律：框架级检索式第一尝试 + 三维度并行（不可止步①）；逆向分解仅空白无人区 fallback；评估≠修改（本报告为外部 artifact，不折回技能）。

---

## 一、检索式（框架级·禁用完整项目词）

- 领域：AI Agent 方法论 / 软件工程改进
- 分类：基于外部基准/文献改进现有代码或设计的流程
- 必要边界：LLM / 自主 Agent
- 检索词（均为原生词，未用 "ext-benchmark-fix"）：
  - `benchmark existing implementation against external best practices LLM`
  - `literature-driven software artifact improvement retrieval augmented`
  - `compare existing code with state of the art external reference automated improvement`
  - `agent skill improvement via external example mining benchmark methodology`

## 二、三维度判定

### ① 存在性 — 存在且丰富（框架级 twin 命中）
| 来源 | 命中 | 与本技能关系 |
|------|------|--------------|
| 本库 `research-reference-implement` | 调研→对比→参考实现→修正回馈 | 1:1 对应；评估≠修改纪律一致 = **框架级 peer** |
| SkillFlow (arXiv:2604.17308) | 终身技能发现与演化 benchmark，经验外化为技能 patch | 兄弟 lineage（机器自演进） |
| OpenSkill (arXiv:2606.06741) | 开放世界知识获取→候选技能→虚拟任务测试筛选 | 兄弟 lineage；"检索最佳实践/源码示例"对应本技能检索步 |
| SkillFoundry | 异构资源挖掘技能 + 闭环验证，71.1% 区别于现有库 | 兄弟 lineage；闭环验证可增强本技能可复审化 |
| SkillsBench / SkillLearnBench | 技能质量评测基准 | 评价维度参考 |
| RAG-in-SE 综述（软件学报 2026） | 检索增强生成在软件工程 | 本技能"检索外部 lineage"步骤的原生 lineage 锚定 |
| WALL / smartdiff / Augmenting-LLM-static-analysis | 代码对比改进工具 | 本技能"对比修正"步骤的工程对应 |

### ② 更优替代 — 部分、非严格更优
- `research-reference-implement` 是最接近 peer，覆盖核心流。
- 本技能增量价值使其**不冗余**：
  - (a) 空白无人区组件分解分支（其假设参考物存在、未覆盖该下钻）；
  - (b) 检索式禁用完整项目词 + 三维度不步① 的明确纪律；
  - (c) 案例库正向积累形（替代负向评估）。
- 学术 lineage 属"机器自演进技能"粒度，与本技能"人导向对标工作流"**异粒度**，是补充而非替代。

### ③ 更优解法 — 通用情形无严格更优范式
- SkillFoundry「自动挖掘外部资源→闭环验证→技能库」是互补方向（针对"改进技能库"窄情形），非通用替代。
- 通用"任意现有项目外部对标"仍以**人本三维度 + 空白无人区分解**为适当范式。

## 三、裁决（按技能自身纪律）
- 框架级有 twin → **不进入组件分解**（守铁律②·分解仅空白无人区 fallback）。
- 无严格更优替代/范式 → **不废弃**本技能；按"存在→适配/参考"采纳有用部分：
  - **适配**：将 `research-reference-implement` 列为框架级 peer，SKILL.md 交叉引用（待授权）。
  - **参考**：OpenSkill/SkillFoundry 的「闭环验证/虚拟任务测试」可增强本技能"可复审化"节（rubric 外增可选验证）。
  - **参考**：RAG-in-SE 作为"检索外部 lineage"步骤的原生 lineage 锚定。

## 四、反模式自检（本任务实证）
- 若用完整项目词 "ext-benchmark-fix" 检索 → 仅返回自身/克隆，无 ②③ → **印证禁用完整项目词**机制根因。
- 框架级已命中丰富 twin → **印证"分解仅 fallback"纪律正确**，本次未误下钻组件级。

## 五、待授权落地的建议
- A：SKILL.md 增加与 `research-reference-implement` 的交叉引用（铁律衔接）。
- B：`references/cases.md` 追加 Case 2（本自检索）作为狗食示范。
- C：可复审化节补「可选闭环验证」参考 OpenSkill/SkillFoundry。

（以上 A/B/C 均属修改技能资产，按评估≠修改纪律需显式授权后执行。）
