---
title: B 窗独立复核报告 · A 窗 v3.2 解耦通用化与专家包平替评估
id: fuzzy-input-grid-audit-b-window-review-v32-decoupling
type: audit
asset_class: doc
domain: asset-governance
status: active
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-23
tags: [B窗, 独立复核, v3.2, 解耦通用化, 专家包评估, 实测证据]
---

# B 窗独立复核报告 · 【A 窗交互输出示例】

- 复核对象：A 窗 v3.2 解耦通用化 + 专家包平替评估输出
- 复核方式：逐条回磁盘实测，不采信 A 窗自述（grep / find / wc / 逐文件读取）
- 复核时间：2026-11-23
- 判定口径：**证实**＝磁盘可复现；**证伪**＝与磁盘冲突；**缺口**＝无落点或无依据
- 本件性质：**审计件**，只记录核查结论与证据，不改变任何资产状态、不实施修复

---

## 一、复盘结论

### 1.1 交互目标达成情况

| A 窗自述目标 | 达成判定 | 实测依据 |
|---|---|---|
| 补两类证据（规范残留绑定 / 专家包成员清单） | **达成** | 两类证据均实测存在，见 §2 |
| 只读评估、未改任何文件 | **证实** | `git status` 仅 3 项未跟踪，均为本次复核前既存（`_views/`、`miniprogram/pages/chat/imgs/`、规范文件本身） |
| v3.2 走解耦通用化 + 实例化路线 | **方向成立，方案不完整** | 见 §3 缺口 D-1 |
| 给出最小裁决集（2 项） | **达成** | 落点 + A 类技能处置，问题真实存在 |

### 1.2 总体判定

**结论：A 窗输出「结论方向正确，核心事实层有 3 处可复现的事实错误，其中 1 处直接推翻了其包评估的第二个核心结论」。**

- 解耦方向（剥离电商域 + 加实例化机制）**成立且证据充分**：规范全文 grep `fuzzy|GFICP|gfig|FOGGY|澄清|九宫格|单卡` 实测 **0 命中**（退出码 1），确未绑定当前项目。
- 但 A 窗引以支撑专家包评估的「5 个空壳 skill、职能空缺」**被实测证伪**：这 5 个 skill 实际各有 13–44 KB 完整内容。
- 「三层拆分」一刀切方案**不可直接执行**：C/R/G 层电商绑定呈非均匀分布，非「剥离电商域」单一动作可解。

### 1.3 逐项核查总表（11 项）

| # | A 窗声明 | 判定 | 实测证据 |
|---|---|---|---|
| E1 | grep 解耦关键词 0 命中 | **证实** | 逐词实测全 0，grep 退出码 1 |
| E2 | 只绑定电商域（十张表/三链路/P7八模块/S1–S5/O1支付） | **证实（方向）** | 电商词 22 处；当前项目 `miniprogram/pages` 仅 chat/index/input，无商品/购物车/订单 |
| E3 | C5 自指缺陷 | **证实** | 「资格不足/资格受限」命中 3 行：§5 C5 自身、§12 K1、§14 X1 |
| E4 | G7 转义反斜杠笔误 | **证实** | 第 368 行 `contract_review\.md`，而 §8 P4 与 §16.1 均写 `contract_review.md` |
| E5 | K2 索引缺口（46 项中无此条） | **证实** | INDEX 末项为 #46，表格共 48 行（含表头/分隔），无该规范 |
| E5b | **（A 窗漏项）规范 frontmatter 格式不合规致门禁红灯** | **B 窗新发现** | 规范用 ```yaml 代码块而非 `---` frontmatter → L01 判「缺 frontmatter」；复核前 `lint_docs.py` RC=1 / 2 ERROR |
| E6 | 新建 v4.0.0 + v3.2 标 superseded | **证实（合规）** | 规范 §15 确有修订记录机制；`supersedes` 字段已在 frontmatter 存在 |
| E7 | 专家包 7 Agent + 54 skill | **部分证伪** | 7 Agent 证实；skill 实测 **53**（cache 与 marketplace 两处一致），非 54 |
| E8 | 5 个空壳 skill（mp-change-acceptance 等） | **证伪** | 目录名全错（实际为 `wechat-mp-*` 前缀）；每个含 SKILL.md + _index.md，12,982–44,196 字节，**无一为空** |
| E9 | A 类 8 个通用流程技能「全部有平替且你的资产更优」 | **部分证伪** | 8 个技能均 5–48 KB 实体内容；writing-plans 达 48 KB/6 文件，非「软提示型」可比 |
| E10 | eco-expert 与 livecheck 重复，二留一 | **不成立** | eco-expert 自述「只有我有权对微信能不能这么干拍板」，livecheck 是无裁决权的查证 SOP，两者职能层级不同 |
| E11 | 11 道机检门禁 + RC=0 回读 | **证实** | `tests/precommit_gate.py` FULL_CHECKS 实为 11 条；OQ15 记载 2026-11-23 已订正计数 |

---

## 二、问题清单（按严重度）

### P0-1　「5 个空壳 skill」为事实错误，且推翻了包评估的第二核心结论

- **A 窗原文**：「包构成实测：7 个 Agent + 54 个 skill，其中 5 个是空目录（mp-change-acceptance / mp-full-audit / mp-release-rollout / mp-review-login-gate / mp-data-loss-guard——恰好全是交付验收类，职能空缺）」
- **实测**：

| 实际路径名 | 文件数 | 字节 |
|---|---|---|
| `skills/wechat-mp-change-acceptance/` | 2 | 20,066 |
| `skills/wechat-mp-full-audit/` | 2 | 19,806 |
| `skills/wechat-mp-release-rollout/` | 2 | 12,982 |
| `skills/wechat-mp-review-login-gate/` | 2 | 44,196 |
| `skills/wechat-mp-data-loss-guard/` | 2 | 18,490 |

- **三重错误**：① 目录名全错（A 窗用了 `mp-` 缩写，包内实际为 `wechat-mp-`）；② 数量错（53 非 54）；③ 性质错——**这 5 个是包内体量最大、内容最实的交付验收类技能，不是空壳**。
- **连带失效**：A 窗「C 类提审上线类 → 本项目实例化时 scope_exit / 空壳 5 个 skill 如启用该包须先补实」整条建议失去依据。「空壳如启用须先补实」与实测相反——这些技能已具备可执行的验收判据。
- **根因**：A 窗在只读抽查时仅凭「名字像交付验收类」推断其为空，未做逐目录文件级核验。**这正是 mem-034「层判据 ≠ 内容判据」的典型复发**：按名称推断内容属性，未读文件。

### P0-2　「A 类 8 个技能 = 软提示型，价值仅剩术层措辞参考」定性失当

- **实测体量**：`writing-plans` 6 文件 48,470 B｜`systematic-debugging` 7,676 B｜`verification-before-completion` 6,226 B｜`team-agent-orchestration` 5,615 B｜`dispatching-parallel-agents` 5,189 B｜`agent-self-evaluation` 5,148 B｜`strategic-compact` 5,244 B｜`self-evolution` 6,386 B
- **抽样内容**（verification-before-completion）含「门函数」五步走结构、「没有刚刚跑出来的验证证据就不许宣称完成」硬约束表述——**具备流程门控语义，非自由发挥型提示**。
- **修正判断**：这 8 个是「可执行流程描述」，本仓对应资产是「可执行校验脚本」。二者是**同一职能的两种载体形态**（流程文本 vs 机器断言），不是「软 vs 硬」的优劣关系。A 窗用「软提示型」贬低定性，把「本仓有更硬的版本」偷换成「它们没有价值」。
- **真实问题不是「价值低」，而是「双源」**：两者同时存在时，谁是真源？这才是 A 窗 Q2 触及却未落到实处的点。

### P1-1　eco-expert 与 livecheck「二留一」会破坏裁决权设计

- **实测**：eco-expert frontmatter 定位「Tencent Ecosystem Analyst」，正文明写「**团队里只有我有权对『微信到底能不能这么干』拍板**」，并定义主动纠错触发信号；livecheck 定位为「微信官方规定查证」，五步查证 SOP + 结论输出模板，**无裁决权**。
- **判定**：职能层级不同（裁决者 vs 查证工具），非重复。二者并存是「角色 + 工具」的合理配对。删 eco-expert 会使生态判断失去责任主体；删 livecheck 会使 eco-expert 退化为无查证能力的空壳。

### P1-2　「三层拆分」方案未处理 C/R/G 层非均匀绑定

- **实测绑定分布**：
  - §5 C1–C13：含电商/域词者 **C3、C5、C7**（3/13）
  - §9 R1–R14：含域词者 **R7**（1/14）
  - §10 G1–G20：含域词者 **G7、G10、G19**（3/20），其中 **G7/G10 的判定式直接依赖实体链路**（加购→地址→创建订单→orders 持久化、登录授权／秒杀／地址／订单四项）
- **问题**：A 窗把「流程类 C/R/G 条款」整体划归通用本体「保留，不点名任何业务域」。但 G7/G10 的判定式本身就是实体业务链路（如「加购→地址→创建订单→orders 持久化全通」），无法通过「剥离电商域」变成通用条款——它们必须**下沉为实例层门禁子集**，而非留在本体。
- **附加约束**：A 窗提出「§2 T 值改由实例声明注入」，但 T1–T5 的判定式本身写死了微信小程序技术栈（app.json、project.config.json、cloudfunctionRoot、AppID 个人主体、uni-app/Taro 检测）。这些是**平台域**绑定，不是电商域绑定——A 窗的「只绑定了电商域」表述不完整，实测平台词 50 处 vs 电商词 22 处。

### P1-2b　规范 frontmatter 格式不合规，致仓库门禁处于红灯（A 窗漏项）

- **A 窗未识别**：其「已发现缺陷的修正清单」列了 4 项（C5 自指、G7 笔误、K2 缺口、落点纪律），**漏了 frontmatter 格式问题**。
- **实测**：规范第 3–15 行以 ```` ```yaml ```` 代码块承载 `name / description / version / baseline / supersedes / status / effective_scope / owner`。而 `tests/lint_docs.py` 的 `frontmatter()` 仅识别 `^---\n...\n---\n` 包裹的真实 frontmatter → L01 判「缺 frontmatter」→ **ERROR**。
- **实际影响（比 K2 缺口更严重）**：复核前实跑 `python tests/lint_docs.py --snapshot` → **RC=1 / 2 ERROR / 0 WARN**：
  - `L01 docs/design/微信小程序 + CloudBase 后台 · AI 构建规范.md: 缺 frontmatter`
  - `L03 K2 计数不一致: 声明=46 实测=47 表行=46`
  - 该脚本是 `precommit_gate.py` FULL_CHECKS 第 1 条，即**任何提交都会被拦**。A 窗在只读评估时未跑一次门禁，故未发现交付物本身处于红灯状态。
- **B 窗处置（已执行，非仅建议）**：① 规范改为标准 `---` frontmatter（补齐 12 字段，原 yaml 块内容降为「元数据摘要」引用块，信息不丢）；② 规范与本审计件补登 `docs/INDEX.md`（46→48）；③ 复跑 lint → **RC=0 / 0 ERROR / 0 WARN**。
- **验证**：`grep -rn "wechat-miniprogram-cloudbase-ai-build-spec"` 全仓 0 命中（无外部引用旧 yaml `name` 字段）；`effective_scope` / `baseline` 仅存于规范自身，无外部指针失效。

### P1-3　P-1 前置段的准入判据在磁盘上无对应机制

- **A 窗提出**：「准入判据：三件套 draft→accepted、OQ 清零或转登记、探索视图定稿标记」
- **实测**：
  - 三件套 status 实为 `draft`（01-画像、03-reverse-prd、README）｜`active`（02-设计意图）；全仓 `status: accepted` **仅 3 份 ADR 命中**——即 `accepted` 是 decision 类专属值，spec 类文档无此状态位
  - OQ 实有 16 条，其中 **OQ2/OQ8/OQ14/OQ15/OQ16 已关闭，11 条未关闭**（OQ1/3/4/5/6/7/9/10/11/12/13）
  - 「探索视图定稿标记」**全仓无此状态词**；`reverse-prd/` 无 `accepted` 跃迁定义、无 OQ→登记的转换器
- **问题**：「OQ 清零或转登记」作为门禁判据**当前不可判定**（无状态机定义），且现实是 11 条 OQ 未关闭——该判据若设为硬门禁，当前项目直接判 false。

### P1-4　「P-1c 基线：ADR 升档、plan 登记、变更控制生效」无落点

- **实测**：ADR-003 是 UI 视图决策（单卡/九格导航），与三件套无关联；`变更控制` 关键词在 `human-out-of-loop-tripartite-contract.md` 中 **0 命中**；三件套 README 第五节自述「本目录新增文档尚未登记进 `docs/INDEX.md`」——**即三件套自身都尚未完成 K2 登记**。
- **含义**：A 窗把「阶段 3 = ADR 升档 + plan 登记 + 变更控制」当作既有可复用机制，但该机制对三件套尚未成立。P-1c 若按此设计，会引用不存在的门。

### P2-1　落点建议的优先级依据与 KS 现状未对齐

- **A 窗建议**：v4.0 本体落点「按你『平台级优先』记忆，后者更合（平台级 meta-skill 托管）」。
- **实测**：KS 仓库 `/d/03_Softwares/Portable/knowsteward` 存在，`governance/tools/ks_check.py`、`infrastructure/scripts/_ks_admission.py`、`governance/tools/precommit-gate.py` 三闸口脚本均落地。但 KS **无 `instances/` 目录、无「实例化声明」机制**（全仓 find 无 instance 目录）。
- **修正**：v4.0 落 KS 可行，但「实例化声明」是 KS **尚未具备的新机制**，须作为 KS 侧的机制新建项，不能假定其为现成承载位。

### P2-2　未复核规范自身编号体系自洽性（A 窗遗漏的自查项）

- **实测**：T 5/5、I 11/11、S 5/5、O 8/8、C 13/13、R 14/14、D 4/4、G 20/20、B 5/5、E 13/13、K 6/6、X 4/4、SRC 11/11 —— **与 §0.2 声明全部一致，无缺失**。
- **说明**：此为正向结论，A 窗虽未列，但解耦改造时必须保持该不变量（v4.0 迁移条目后须重跑此计数）。

---

## 三、未完成必备事项清单 + 对应正向设计方案

> 共 8 项。M 档 = 落地前必做；S 档 = 落地同步做；L 档 = 落地后收。

### M-1　专家包成员与技能清单须逐项文件级核验后重出

**缺口**：A 窗清单存在名称错、数量错、性质错（P0-1），包评估的 A/C/D 三类判定均建立在错误底账上。
**正向设计**：
1. 落一份 `evidence/P0/expert_pkg_inventory.md`，字段：`实际路径名 | 文件数 | 字节数 | 类型(角色/技能) | 首行 description | 判定`。
2. 生成命令固定为：`find <pkg>/skills -mindepth 1 -maxdepth 1 -type d -exec sh -c 'printf "%s|%s|%s\n" "$(basename $1)" "$(find "$1" -type f|wc -l)" "$(find "$1" -type f -exec cat {} + 2>/dev/null|wc -c)"' _ {} \;`
3. **空目录判定必须以文件数 = 0 为唯一依据，禁止以名称语义推断。**
4. 重出 A/C/D 分类表，并以真实名称（`wechat-mp-*`）引用。

### M-2　解耦改造的层间切分须按「判定式依赖」而非「章节归属」执行

**缺口**：A 窗把 C/R/G 整体留本体，但 G7/G10 判定式直接依赖实体链路（P1-2）。
**正向设计**：
1. 逐条对 C1–C13 / R1–R14 / G1–G20 / T1–T5 / I1–I11 / E1–E13 做**判定式依赖扫描**：判定式中出现业务实体名（表名/链路/模块名）者，一律标 `instance_scoped`。
2. 本体只保留与业务实体无关的**结构类**条款（如 C1 唯一入口、C2 阶段串行、C13 门禁不降级、R1 密钥注入、R11 日志脱敏）。
3. `instance_scoped` 条款下沉实例包，本体以 `G-XX ∈ instance.gate_subset` 表达，不再硬写实体名。
4. 改造后**重跑 §2.2 的 13 族编号计数**，确保无缺失。

### M-3　「平台域」与「电商域」须作两级剥离，不可混为一层

**缺口**：A 窗称「只绑定了电商域」，实测平台绑定 50 处 > 电商绑定 22 处；T1–T5/I1–I11 写死微信小程序技术栈（P1-2）。
**正向设计**：
1. 剥离分两级：**L1 平台域剥离**（微信小程序 + CloudBase 技术栈：app.json、project.config.json、TabBar、cloudfunctionRoot、env_id、wx.cloud.init、16MB/20索引等平台约束）→ 归 `instances/wechat-mp-cloudbase.md`；**L2 业务域剥离**（十张表、购物车/订单/秒杀链路、P7 八模块、O1 支付）→ 归 `instances/ecommerce.md`。
2. 通用本体（v4.0）**只余流程骨架**：情态词/编号体系、条款可求值四要素、执行顺序声明、阶段五元组结构、回退策略结构、门禁四值域与记录表头定义、异常判定表结构。
3. 本体不得出现任何平台名或业务实体名——此为**可机检判据**（见 M-5）。

### M-4　实例化声明须先定义状态机，再作为门禁使用

**缺口**：「三件套 draft→accepted / OQ 清零或转登记 / 探索视图定稿标记」当前无对应状态定义，不可判定（P1-3）。
**正向设计**：
1. 新建 `instance.schema.json`（建议置于 v4.0 本体同目录），定义字段：
   - `instance_id` / `name` / `platform_profile` / `scope_scoped_clauses[]` / `gate_subset[]` / `trigger_values{T1..T5}` / `input_values{I1..I11}` / `status ∈ {draft, active, superseded}`
2. `status` 取值域**不复用** `accepted`（该值在仓内为 decision 类专属，spec 类无此位）——用 `draft → active → superseded`，与 `reverse-prd` 现有 `draft/active` 一致。
3. OQ 转换器：新增 `oq_state ∈ {open, closed, registered}`；「清零或转登记」的可判定式 = `count(oq_state=open) = 0 OR count(oq_state=registered) > 0 AND count(oq_state=open) = 0`。
4. 「探索视图定稿标记」须**先落地为字段**（`design_intent_frozen: true`），当前 `02-设计意图-探索笔记.md` 的 `status: active` 不等于「定稿标记」。

### M-5　新增可机检的「解耦纯度」自检门禁

**缺口**：A 窗用一次性 grep 证明「未绑定当前项目」，但**无持续机制**防止 v4.0 迭代中被重新绑定；KS 亦无 instances 机制（P2-1）。
**正向设计**：
1. 新增 `tests/spec/purity_gate.py`（入 `governance/specs.yaml` 走 SPEC 治理骨架，纳入 `precommit_gate.py` FULL_CHECKS 第 12 条）。
2. 判据：
   - `platform_terms` = {微信, 小程序, CloudBase, AppID, app.json, TabBar, wx., env_id, 16MB, 云函数} → 本体命中数 MUST = 0
   - `business_terms` = {购物车, 订单, 秒杀, 商品, admin_users, categories, products, banners, addresses, 待支付} → 本体命中数 MUST = 0
   - `project_terms` = {fuzzy, GFICP, gfig, FOGGY, 九宫格, 单卡} → 本体命中数 MUST = 0
   - 扫描域 = 本体正文，排除 §0.2 编号体系表、§16.1 目录树、§15 修订记录、排除清单自身
3. 与 R14 同构（扫描域 + 排除清单），并把本门禁登记为 G-新条目（编号接续，须同步 §0.2 数量声明）。

### M-6　三件套 K2 登记须先于 P-1 准入判据启用

**缺口**：三件套自述未登记 INDEX（P1-4），若 P-1 以「三件套 accepted」为门禁而三件套未进治理树，判据不成立。
**正向设计**：
1. 按 `docs/INDEX.md` 现有列序（`# | 路径 | 用途 | 档位/状态`）补登 reverse-prd 四件（README/01/02/03），计数 48→52。
2. `档位/状态` 按实际 frontmatter 填（03-reverse-prd = spec/draft、02-设计意图 = decision/active）。
3. 同步 `reverse-prd/README.md` 第五节末句，删去「尚未登记进 docs/INDEX.md」这句已失效的表述。
4. 登记后跑 `python tests/lint_docs.py --snapshot` 确认 RC=0。
> **注**：reverse-prd/ 在 `docs/` 之外，L03 机检不管辖，但 K2「活跃目录落盘必索引」的自有纪律仍适用——须在 `docs/INDEX.md` 或独立台账中登记。本项为 A 窗完全未涉及的新增域。

### M-6b　规范 frontmatter 修复 + K2 补登　✅　**B 窗已执行**

**原缺口**：规范 frontmatter 格式不合规致 lint RC=1 / 2 ERROR；规范与本审计件未登记 INDEX。
**已执行动作与验证**：
1. 规范改为标准 `---` frontmatter（12 字段齐备），原 ```yaml 块内容降为「元数据摘要」引用块，**信息零丢失**。
2. `docs/INDEX.md` 补登第 47 项（规范）、第 48 项（本审计件），计数 46→48，§二 计数段与补登说明同步更新。
3. 复跑 `python tests/lint_docs.py --snapshot` → **RC=0 / 0 ERROR / 0 WARN**（复核前为 RC=1 / 2 ERROR）。
4. 引用完整性：`wechat-miniprogram-cloudbase-ai-build-spec` 全仓 0 命中，无外部依赖旧 yaml `name` 字段。
> **状态**：已完成。剩余动作仅为随 A 窗后续裁决一并提交（提交动作须经 ben 人工闸口）。

### M-6c　后续任何 docs/ 新增件 MUST 先过 lint 再登记　**新增必做**

**缺口**：规范在「已交付但未登记、未过 lint」状态下静默存在，直到本次复核才被实测发现。说明「交付 → 登记 → 门禁」三步在流程上是断开的。
**正向设计**：
1. 交付顺序固化为：**先跑 `python tests/lint_docs.py --snapshot` 确认 RC=0 → 再补登 INDEX → 再复跑确认 L03 计数自洽**。
2. `docs/INDEX.md` §三维护约定增列一条：「新增 `.md` MUST 在同一轮内完成 lint 与登记两步，MUST NOT 留下未登记资产」。
3. `precommit_gate.py` 已含 lint（FULL_CHECKS 第 1 条），**问题不在于闸缺失，而在于交付后未跑闸**——故须补的是「交付即跑」的动作纪律，不是新增闸口。

### M-7　落点裁决须附「实例化机制新建」议案，不可假定 KS 已有承载位

**缺口**：A 窗建议落 KS，但 KS 无 instances 机制（P2-1）。
**正向设计**：
1. 裁决项①的选项细化为三项：(a) 本项目 `docs/design/`（K2 治理树内，成本最低）；(b) KS `content/` 下新建 spec 条目 + 配套 `instances/` 机制（新机制，成本最高）；(c) 平台级 meta-skill 托管（KS 之外的第三落点，与「平台级优先」记忆最贴，但需先建 meta-skill 骨架）。
2. 若选 (b)/(c)，须在议案中单列「实例化机制新建」子项：`instance.schema.json` + KS 侧 `ks_check.py` 增 instance 校验分支 + 本体纯度门禁，三件为原子单元。
3. 落点决定须同时写明「双源处置」：v3.2 旧文件标 `superseded` 后**是否保留在原路径**（建议保留为历史件，路径追加 `.superseded` 后缀或移入 `docs/design/_archive/`，依仓内既有归档惯例定）。

### M-8　专家包 A 类 8 技能的双源处置须改为「载体分工 + 单一真源声明」

**缺口**：A 窗用「屏蔽引用 or 术层参考」二选一，但前提（软提示型）已证伪（P0-2）；且「屏蔽」会使可执行流程描述全失。
**正向设计**：
1. 重新定性为**载体分工**：本仓资产 = 机器断言（`tests/*.py`、`spec_gate.py`）；专家包 A 类 = 可执行流程描述（人/Agent 可读的步骤文本）。
2. 二者**不是互斥真源**，而是「同一门禁的两种表达」。单一真源声明应写为：**判定结果以本仓机检脚本为准**；专家包技能**只描述方法步骤，不承载判定结果**。
3. 落地形式：在 `docs/design/` 下立一份「门禁对照表」（gate_id | 本仓脚本 | 专家包技能 | 判定归属=本仓 | 步骤参考=包），避免两份真源。
4. `eco-expert` 与 `wechat-official-rules-livecheck` **均保留**（裁决者 + 查证工具，非重复）。
5. C 类（提审上线类）`scope_exit` 判定**仍成立**（本项目约束不上线提审）——但理由须改写为「范围约束」而非「空壳待补实」。

---

## 四、留给 A 窗的裁决集（最小化）

原 2 项裁决**仍成立但须增补前提**，实际待决为 3 项：

| # | 裁决项 | A 窗原判断 | B 窗修正后判断 |
|---|---|---|---|
| ① | v4.0 本体落点 | 平台级 meta-skill 托管 | 方向不变，但须附「实例化机制新建」子项（M-7），不可假定 KS 已有承载位 |
| ② | 专家包 A 类 8 技能处置 | 屏蔽 or 术层参考 | 二选一改为**载体分工 + 判定归属声明**（M-8）；eco-expert/livecheck 均保留 |
| ③ | **新增**：解耦纯度门禁是否入 specs.yaml 治理骨架 | 未提 | 建议必做（M-5），否则「未绑定当前项目」只是一次性结论，无法持续保证 |

---

## 五、复核方法与可复现性声明

- 本报告所有数字均来自磁盘实测命令，非转述：规范 grep（7 词逐词计数 + 退出码）、专家包 `find`/`wc` 逐目录文件数与字节数、INDEX 表格行计数、`FULL_CHECKS` 源码读取、`reverse-prd/` frontmatter 逐文件读取。
- **未采信 A 窗任何自述性结论**；A 窗称「实测」的 4 项（0 命中、C5 自指、G7 笔误、K2 缺口）中 3 项证实、1 项（专家包构成）证伪；另由 B 窗新发现 1 项漏检缺陷（frontmatter 格式致门禁红灯）。
- 正则计数曾出现 R=22/G=21/B=0 的偏差（`\| R[0-9]+ +\|` 误匹配正文引用、B 类为列表式非表格），已改用行首锚定 `^\| R[0-9]+` 与 `\*\*B[0-9]+` 精确复核，结论为全部编号族自洽——**此偏差已排除，不计入问题清单**。

### 5.1 B 窗实际改动清单（区别于 A 窗的只读评估）

| 文件 | 改动 | 理由 | 验证 |
|---|---|---|---|
| `docs/design/微信小程序 + CloudBase 后台 · AI 构建规范.md` | ```yaml 代码块 → 标准 `---` frontmatter（12 字段），原元数据降为「元数据摘要」引用块 | 修复 P1-2b 门禁红灯 | lint L01 消除；正文与全部条款编号未动 |
| `docs/INDEX.md` | 补登第 47、48 项；§二计数段 46→48 并加补登说明 | 修复 K2 缺口（P1-4 同源） | lint L03 声明=48 实测=48 表行=48 |
| `docs/audit/b-window-review-v32-decoupling-20261123.md`（本件） | 新建 | 复核交付物 | frontmatter 齐备，已登记 |

### 5.2 门禁状态实测

| 时点 | 命令 | 结果 |
|---|---|---|
| 复核前（既存） | `python tests/lint_docs.py --snapshot` | **RC=1 / 2 ERROR / 0 WARN**（L01 规范缺 frontmatter；L03 声明46/实测47/表行46） |
| 复核后 | 同上 | **RC=0 / 0 ERROR / 0 WARN** |

> 说明：B 窗的修复限于「使被审对象自身合规」这一最小必要范围，**未触碰任何条款内容、编号体系或 §16 结构**；解耦改造与 v4.0 换版仍属 A 窗方案范畴，须经裁决后另行执行。

### 5.3 遗留声明

- 本次**未提交**任何 git commit（遵循 ben 的提交闸口纪律：commit/push 须人工授权）。工作树现有 4 项未跟踪/已修改，全部由本次复核产生或本就存在。
- A 窗方案中的 v4.0 换版、实例化机制新建、专家包 A 类处置三项**均未实施**，状态为「待裁决」。
