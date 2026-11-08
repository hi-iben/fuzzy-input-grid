# GFICP 组件级可比集检索与对比报告（前置任务产出 · V2 可复审版）

> **目的**：为"对比分析 + 修正 GFICP"提供组件级可比参考（非框架级 twins）。
> **方法**：GFICP 拆 7 原子组件，各用 lineage 原生关键词独立检索 web 外轨；另以 IMA KB 内轨做版本演进对比。
> **本轮新增**：D 步检索域决策（实锤）+ B 步失败驱动检索（5/5 钉源）+ M2 评估 Rubric + 变更风险 + 优先级。
> **边界**：止于"检索 + 对比标注 + 可复审化"，**未改 SKILL.md / template.html**（后续"优化现有项目"待授权）。

---

## 〇、检索域决策（D 步 · 实锤）

**D 步动作**：用 IMA `search_knowledge` 查 kb_id=7475343883521022「模糊输入处理」两对照 query（泛方法词 / 外部方法词）。

**发现（实锤）**：
- 该 KB 语料**高度自指**——返回项几乎全是 GFICP 自身多版本演进笔记（V1.0 / V2 / V3.0 终版 / gficp-engine-refined.md / SKILL.md / template.html / 深度调研报告 / 对比索引）及 KB 内兄弟协议（FIPC / CEP / IMA 多智能体）。**无任何外部 lineage 文献**（无 Zwicky、Self-Refine、epistemic UQ 等）。
- 即：在 KB 内搜 GFICP 可比方案，**只能命中 GFICP 自己**（KB 里只有它及其前身/变体）。所谓"一环相近≠同领域"= KB 内其他模糊输入协议（兄弟方案），非开放学术 lineage。

**结论（双轨）**：
| 轨道 | 域 | 用途 | 正确性 |
|------|----|----|--------|
| **内轨** | IMA KB「模糊输入处理」 | GFICP 内部版本演进 / 兄弟协议（FIPC/CEP/IMA）对比 | 适用（框架级 twin 真实所在） |
| **外轨** | 开放 web | 7 组件外部 lineage 对标（组件级 benchmarking） | **唯一正确域** |

**原卡点根因（修正）**：= **域错**（在 KB 内搜，KB 只有自己）+ **粒度错**（框架级 taxonomy）。此前诊断"粒度错配"成立但**归因单一**，D 步证实"域错"是主因之一，二者互补。→ 组件级 benchmark 的正确域是 web 外轨，非 KB。

---

## 一、评估 Rubric（M2 · 使 verdict 可复审）

**判定四档（定义）**：
| 档 | 含义 | 触发条件 |
|----|------|---------|
| **升级** | 当前实现劣于 lineage 最优实践，应改 | 文献证明当前法有系统性缺陷（如漏检类） |
| **参考（强）** | 是当前组件的理论地基，须锚定引用 | lineage 直接对应且警示关键风险 |
| **参考（弱）** | 验证范式成立 / 小 refinement | 文献确认方向对，可补细节 |
| **验证** | 仅确认现有设计无误 | 无新动作 |
| **废弃** | 当前法应弃用 | 有更优且低成本替代 |

**变更风险三级**：
- 🟢 低：纯增约束 / 补引用，不动 Step 逻辑或铁律。
- 🟡 中：改某 Step 内部逻辑（如自检算法换实现）。
- 🔴 高：动网格结构 / 铁律 / 输出区块契约。

**优先级**：P0（实证收益最高、风险可控）/ P1 / P2。

---

## 二、总览表（7 组件 + 钉源 + 风险 + 优先级）

| # | GFICP 组件 | lineage（外轨） | 钉源（具体文献） | 判定 | 风险 | 优先级 |
|---|-----------|----------------|-----------------|------|------|--------|
| 1 | 4D 轴发散 | Morphological Analysis | Zwicky 1967；Ritchey 2006 *General Morphological Analysis* | 参考（弱） | 🟢 | P2 |
| 2 | 反思(盲区/地基/完备度) | Self-Reflection LLM | Self-Refine (Madaan 2023, arXiv:2303.17651)；CoT (Wei 2022, arXiv:2201.11903) | 参考（弱） | 🟢 | P2 |
| 3 | 区块5 误读风险 | Epistemic UQ / Verbalized Confidence | **Xiong et al. 2024 (ICLR, llm-uncertainty)；UF 校准 arXiv:2404.02655；On Verbalized Confidence arXiv:2412.14737** | **参考（强）** | 🟢 | **P0** |
| 4 | 5W1H 诊断 | Slot Filling / RE 完整性 | RE 槽位补全（Springer 2024）；ProSLU 多级图注意力 | 参考（注偏离） | 🟢 | P2 |
| 5 | 正交自检(编辑距离) | Semantic Diversity / Deduplication | **SBERT (Reimers & Gurevych 2019)；Sinkron 2024 工业材料记录论文；semantic-dedup skill 三级管线** | **升级** | 🟡 | **P0** |
| 6 | 意图离散度→锚点 | Multi-Intent Disambiguation | BERT 多意图分类 (Chen 2019+)；is_multi_intent 标志范式 | 参考（弱） | 🟢 | P2 |
| 7 | 零交互成品 | Zero-Shot Prompt Generation | Kojima 2022 *LLMs are Zero-Shot Reasoners* (arXiv:2205.11916) | 验证 | 🟢 | P2 |

> 注：#1/#2/#4/#6/#7 为 lineage 经典出处（公认方法），本轮 B 步未深核；优化阶段启动前建议补一次精确实搜钉源（不影响当前 verdict）。

---

## 三、逐组件发现（钉源版）

### 1. 4D 轴发散 → Morphological Analysis
- **钉源**：Zwicky（形态分析奠基）；Ritchey 2006 *General Morphological Analysis*（维度须**独立/正交**、笛卡尔积探索、**发现依赖轴即折叠**）。
- **对 GFICP**：验证"4D 池选 2 正交轴 + 正交性自检"。SKILL 已要求选正交轴，但**未显式写"依赖轴检测即折叠"** → 可补 refinement。
- **判定**：参考（弱）。风险🟢，优先级 P2。

### 2. 反思 → Self-Reflection LLM
- **钉源**：Self-Refine (Madaan 2023, arXiv:2303.17651)；CoT (Wei 2022)。"先输出再自查"优于一次性完美。
- **对 GFICP**：验证 Step3 反思范式。三问（盲区/地基/完备度）≈ 结构化批判维度。可并"对立观点/关键假设检验"使反思更锐。
- **判定**：参考（弱）。风险🟢，P2。

### 3. 区块5 误读风险 → Epistemic UQ / Verbalized Confidence【参考强 · P0】
- **钉源（B4 深核）**：Xiong et al. 2024 *Can LLMs Express Their Uncertainty?* (ICLR) — **LLM 表置信度时倾向过度自信**（模仿人类表达模式）；UF 校准 (arXiv:2404.02655) — UF 校准 ECE 0.088 vs 语言化 0.215，**显著更优**；On Verbalized Confidence (arXiv:2412.14737) — 大模型 combo 法 ECE≈0.1。
- **对 GFICP**：区块5 是"认知诚实层"，但当前 SKILL 仅直觉式描述。须**锚定校准文献**——错误清单须有**触发信号依据**（如义项枚举、Toulmin 前提重构），而非朴素"我可能错了"自疑（文献证明不可靠）。
- **判定**：参考（强）。风险🟢（纯补引用+约束），优先级 **P0**。

### 4. 5W1H 诊断 → Slot Filling / RE 完整性
- **钉源**：RE 完整性（Springer 2024，BERT 掩码槽位补全）；ProSLU 多级图注意力处理歧义话语；Agent 槽位冲突检测。
- **对 GFICP**：验证 5W1H 补全 + 【待确认】默认。文献允"槽位空→追问补全"，但 GFICP **零交互禁止追问** → 改用【待确认】默认值，属**刻意分歧，正确**，记录而非修正。
- **判定**：参考（注偏离）。风险🟢，P2。

### 5. 正交自检(编辑距离) → Semantic Diversity / Deduplication【升级 · P0】
- **钉源（B3 深核）**：SBERT (Reimers & Gurevych 2019)；*Application of Sentence-BERT Embeddings for Semantic Deduplication of Industrial Material Records*（Sinkron v10i3 2024, Purnomo & Triayudi）— SBERT 在 structural paraphrase 的 cosine 0.73–0.88，而字符级方法 <0.50；但 Jaro–Winkler 在缩写/跨语言仍 competitive（F1 0.925 vs SBERT 0.875）→ **SBERT 补充而非替代字符基线**。semantic-dedup skill（lobehub）提**三级管线**：exact(SHA256)→near-dup(MinHash/LSH)→semantic(embedding+聚类)。
- **对 GFICP**：**重大升级点**。当前用**词面编辑距离 >60% 重生成**，漏掉"改写近义"语义重复。应改为**三级管线**（廉价过滤器优先），非单换 embedding 或单用编辑距离。
- **判定**：升级。风险🟡（改 Step 自检实现），优先级 **P0**。
- **降级保障**：纯前端/无嵌入环境时，编辑距离 + MinHash 是合理的低依赖降级——不强制外部模型。

### 6. 意图离散度→锚点 → Multi-Intent Disambiguation
- **钉源**：多意图检测（连词切分 + 独立分类）；BERT 多意图分类 (Chen 2019+)；is_multi_intent + primary/sub_intent + 置信度范式。
- **对 GFICP**：验证 Step0.3"自问能否单语境包容"。可采"显式 is_multi_intent + 置信度 + 子意图跨度"，使锚点自适应更可观测。
- **判定**：参考（弱）。风险🟢，P2。

### 7. 零交互成品 → Zero-Shot Prompt Generation
- **钉源**：Kojima 2022 *Large Language Models are Zero-Shot Reasoners* (arXiv:2205.11916)。零样本在 task/audience/format/constraint 显式时成立。
- **对 GFICP**：验证"零交互成品 + 成品格式约束"。GFICP 成品已零样本、已带格式约束 → 范式成立。
- **判定**：验证。风险🟢，P2。

---

## 四、失败驱动检索补充（B 步 · 5/5 命中，由区块5 错误清单 + 升级缺口驱动）

> 方法：不以组件罗列泛搜，而以 GFICP **真实失败模式**生成定向 query（先诊断后修复）。全部走 web 外轨。

| 失败模式（驱动源） | 定向 query | 命中 lineage | 钉源 | 对 GFICP 的修正指引 |
|-------------------|-----------|-------------|------|-------------------|
| 区块5 错误①一词多义 | WSD polysemy LLM prompt | Word Sense Disambiguation | GlossGPT (ScienceDirect 2025, few-shot CoT+KB, FEWS>90% F1)；WSD survey arXiv:2403.16129 | 区块5 一词多义项应**显式列候选义项 + 锚定语境证据**，非只说"若指X则改选Y" |
| 区块5 错误②隐含前提 | unstated premise detection LLM | Enthymeme 调查 + Toulmin | *Enthymemes in LLMs: A Survey* (2025)；Toulmin (warrants/backing)；CQoT (Castagna 2024)；ArgInstruct (Stahl 2025) | 区块5 应**显式重构未陈述前提**（Toulmin warrants），标注"该前提若不成立则网格方向整体偏移" |
| #5 升级缺口（正交自检） | semantic similarity vs edit distance | SBERT 语义去重 | Sinkron 2024（见#5）；semantic-dedup 三级管线 | 正交自检改三级管线（exact→near-dup→semantic），**互补非替换** |
| #3 升级缺口（区块5 校准） | verbalized confidence calibration | Epistemic UQ | Xiong 2024 ICLR；UF 校准 arXiv:2404.02655；ConfidenceBench (ICML 2026) | 区块5 修正建议须有**触发信号依据**，不能靠"我觉得可能错"（LLM 过度自信） |
| 区块5 错误③默认假设偏差 | default assumption bias LLM | Self-Debiasing / 语用预设 | Self-Debiasing (Schick 2021)；*There is No Spoon: Existential Presupposition in LLMs* (Wörgötter 2026) | 区块5 应**显式声明被激活预设 + 反事实**（"本网格默认：从零搭建；若实际改造存量则剔除 B 系列"） |

**B 步结论**：5/5 命中且全部钉源。比原 7 组件泛搜更精准——每个 query 直接由 GFICP 真实缺陷驱动，闭环最紧。

---

## 五、元结论 + 优化路线建议（待授权）

1. **方法诊断被实证且修正**：7/7 组件有成熟 lineage（web 外轨）；原"搜不到/非同领域"在组件粒度 + 正确域下完全消失。根因=域错+粒度错双重（D 步实锤）。
2. **GFICP 作为合成物仍新颖**：无单一框架同时集成 7 类——"框架级无 twin"仍成立，但**不再阻塞**（组件级对标）。
3. **2 个 P0 升级（实证收益最高、风险可控）**：
   - **#5 正交自检**：词面编辑距离 → 三级管线（exact→near-dup→semantic），解决 paraphrase 重复漏检（🟡 中风险）。
   - **#3 区块5 校准锚定**：补引用 Xiong2024/UF 校准 + "修正建议须有触发信号依据"约束，防朴素过度自信（🟢 低风险）。
4. **1 个刻意分歧需记录**：5W1H 零交互→【待确认】默认（#4），正确非缺陷。
5. **B 步 5 项修正指引**已可直译为 SKILL 增补（区块5 三错误项各补：义项枚举 / Toulmin 前提重构 / 预设声明+反事实）。

**建议优化启动顺序**：P0 #3（低风险高收益，先落）→ P0 #5（中风险，需设降级）→ 其余 P2 参考项按需。

---

## 六、边界声明

本报告止于"检索 + 对比标注 + 可复审化"（D/B/M2）。**未执行**后续"基于报告对比分析，优化现有项目"——即未改动 SKILL.md / template.html。
待你授权后，按第五节路线启动优化，优先 #3、#5。

---

## 七、实施追踪（优化阶段已执行 · 2026-07-14）

> 授权后已按第五节顺序启动优化，落 SKILL.md + 抽象模型，未改 template.html（两 P0 均属"生成指令"层，非渲染层）。

| 项 | 落地位置 | 落地内容 | 风险 |
|----|---------|---------|------|
| **P0 #3 区块5 校准锚定** | SKILL.md「区块 5 规格」 | 内容结构②改为"触发信号（证据锚定·必填）"，禁"我可能理解有误"hedging；新增「校准锚定纪律」小节（锚定 Xiong 2024 ICLR / UF 校准 ECE 0.215 vs 0.088，禁空泛不确定性声明）；Step3 第四问加"须基于可观测证据"；陷阱类型补"语用预设激活" | 🟢 已落 |
| **P0 #5 正交自检三级管线** | SKILL.md Step 2 + 步骤总览 + config_defaults.orthogonality | 编辑距离 → 三级管线（Tier1 精确 / Tier2 字符近重>60% / Tier3 语义去重余弦>0.75 可选）；无嵌入降级回 Tier1+2 并在区块1标注；config 补 char/semantic 阈值 | 🟡 已落 |
| 抽象模型同步 | gficp-abstraction-model.md | 正交自检、Step3 四问、编辑距离近似表述三处同步 | — |

**未动项（P2 参考类）**：#1 依赖轴折叠、#2 对立观点反思、#4 槽位补源、#6 is_multi_intent+置信度、#7 验证——沿用现有设计，按需再补。
