---
title: 技术债务台账（fuzzy-input-grid）
id: fig-tech-debt-register
type: reference
asset_class: doc
domain: asset-governance
status: active
level: v1.0
version: 1.0.6
language: zh-CN
owner: ben
updated_at: 2026-12-05
tags: [技术债务, 审计置信度, 渲染过程可复现, 契约升级, 取证快照, plan边界净化, 开发者工具回写]
---

# 技术债务台账

> **结论前置**：本文是**项目侧**技术债务的唯一登记处，作用域为 B 窗口《A 窗交互输出示例》复盘审计收口（2026-11-11）产生的遗留项，并承接形态② plan 边界净化回迁的未完成项。现登记 **4 项**：TD-01、TD-02、TD-03 已于 2026-11-23 存量收口 **CLOSED**，TD-04 于 2026-12-05 以「接受并登记口径」关档 **CLOSED**（收口证据见 §二各条目）；其中 TD-01 为流程规则补建，A 窗历史缺口永久保留降档注记。既有「剩余清单 / 待裁定项 / Deferred」各自作用域独立，MUST NOT 合并为总台账，也 MUST NOT 在别处重复登记本台账条目（防双源漂移）。v1.0.3 新增的越界项回迁对账见 §二·补，只持指针、不复制各载体原条目。

## 一、来源与判定

- 来源：B 窗口对 A 窗交互输出的全面复盘与审计，以及本轮针对审计报告自身 4 项缺陷的修订收口。
- 判定依据：两项均属「本轮不可追溯补救、须由后续轮次消化」的遗留项，不构成当前产物缺陷，故按技术债务登记而非列为待办。
- 审计边界（随 TD-01 生效）：**本次审计的核验上限＝产物 HTML；渲染过程不可复现，置信度降一档。**

## 二、债务条目

### TD-01 · 下轮起强制留存 data JSON（渲染过程可复现性债务）

| 项 | 内容 |
|---|---|
| 状态 | **CLOSED**（2026-11-23 收口；流程规则补建完成；历史 A 窗缺口不可追溯补救，降档注记保留） |
| 成因 | A 窗生成产物时把 `variables.json` 作为临时文件清理，工作目录内 `*frd*.json` 实测 0 命中；本轮审计只能核验渲染结果与静态契约。 |
| 影响 | 无法复跑 `render.py` 验证 A 窗那次渲染链路；「30 个有值键／`RAW_INPUT` 527 字／9 格均 ≥179 字」等数值均为不可复验的 A 窗自述，不作为审计证据。 |
| 收口条件 | 下轮起每次渲染，把 `variables.json` 与实际 `render.py --data … --output …` 命令一并留在 `C:\Users\ben\WorkBuddy\<session>\`（**非项目仓**，遵守「渲染产物 MUST NOT 提交进项目仓」护栏），并列入交付清单；此后审计可核验「渲染过程」而非仅「产物」，置信度恢复满档。 |
| 建议方案 | ① 渲染后立即把 data JSON 与命令文本一并落工作目录，不随临时文件清理；② 交付清单增列「渲染输入 + 命令」两项；③ 后续复盘复核时先查该文件是否存在，缺失即按降档置信度处理。 |
| 收口证据 | 站立留痕规则已落 `tests/evidence-manifest.md` §五（适用对象／留痕件／清单登记／仓内锚点可复跑口径／复核口径）；仓内锚点 `pc-ui-a.html`／`pc-ui-b.html`／`pc-ui-a-variant.html` 由 `python tests/verify_pc_ui.py` 内部 fixture 生成、仓内可复跑；A 窗历史 JSON 永久缺失，该次审计降档置信度注记保留，不外延。 |
| 关联 | 技能 `render.py`、`docs/design/pc-ui-contract.md` §二·补 `content_form`；产物 `C:\Users\ben\WorkBuddy\20260328024359\frd-req-optimize-20261111.html`；清单 `tests/evidence-manifest.md` §五。 |

### TD-02 · A 窗产物与新契约的形态不一致（取证快照债务）

| 项 | 内容 |
|---|---|
| 状态 | **CLOSED**（2026-11-23 收口；形态债务刻意不「修复」，只标注保全） |
| 形态标注 | **旧契约合规／新契约 RC=2**：该 A 窗快照在旧 `pc-ui/1.0` 契约下合规；按现行 `pc-ui/2.0` `content_form.fallback_text` 禁用词重渲染将 `RC=2` 被拒。MUST NOT 被读作「产物不合格」或「契约回退」。 |
| 成因 | 本轮把 `content_form.fallback_text.forbidden_regex` 由 `骨架\|最小重组稿是` 收紧为 `骨架\|最小重组稿`（规格真值源与 `contract.json` 同步）后，A 窗产物 `FALLBACK_TEXT` 首行「## 待优化文本 · 最小重组稿」命中禁用词；按新契约重新渲染将 `RC=2` 被拒。 |
| 影响 | 历史快照在旧契约下合规、在新契约下属禁止形态；二者并存，须显式标注，MUST NOT 被读作「产物不合格」或「契约回退」。 |
| 收口条件 | 保留原样并标注「旧契约合规／新契约 RC=2」，作为审计取证快照；如需可展示的合规样本，直接用 `examples/variables-example.json` 重渲染到工作目录（现有合规锚点 `tests/evidence/pc-ui-a.html`），**勿改写历史产物**。 |
| 建议方案 | ① 在交付说明与后续引用处加形态标注；② 不回改、不重渲染覆盖 A 窗产物（保全取证现场）；③ 契约再升级时按同法登记新旧形态差异，不追溯判旧产物失效。 |
| 收口证据 | 仓内无该快照副本（快照在外部工作目录 `C:\Users\ben\WorkBuddy\20260328024359\frd-req-optimize-20261111.html`，未入仓、未回改、未重渲染覆盖）；形态标注已落本条目「形态标注」行；可展示合规样本锚点 `tests/evidence/pc-ui-a.html`。 |
| 关联 | `docs/design/pc-ui-contract.md` §二·补、`contract.json` `content_form.fallback_text`、技能 `verify.py` S12 负向实证。 |

### TD-03 · 形态①验收状态漂移：D7 仍标「待补」

| 项 | 内容 |
|---|---|
| 状态 | **CLOSED**（2026-11-23 收口） |
| 成因 | 形态② plan v0.1.0 的 S1 曾纳入「对账 D7 等存量状态漂移」。实测 `tests/INDEX.md` A11（U11）已 PASS、`tests/templates/pc-ui-variant.html` 与产物锚 `tests/evidence/pc-ui-a-variant.html` 已在场，而 `miniprogram-ui-spec.md` §9.1 裁定表仍记 D7「A4′ 双模板 A/B｜待补（不标已完成）」，两处口径不一致。 |
| 归属 | **形态①验收**，非形态②前端 UI 落地边界；真值源为 `miniprogram-ui-spec.md` §9.1 与 `tests/INDEX.md`。 |
| 影响 | 规格裁定表滞后于实测验收；属文档状态漂移，不影响形态①实现，也不构成形态②前置缺口。 |
| 收口条件 | 由归属载体按各自纪律订正：回 `miniprogram-ui-spec.md` §9.1 把 D7 状态与 `tests/INDEX.md` A11 / U11 实测对齐（升版本 + 修订记录）；本文 MUST NOT 复制该裁定表。 |
| 建议方案 | ① 先复跑 `python tests/verify_pc_ui.py` 确认 U11 PASS；② 在规格文档定向改状态并留修订记录；③ 收口后本台账把状态改 `CLOSED` 并附命令输出。 |
| 收口证据 | ① 复跑 `python tests/verify_pc_ui.py`：**U11 PASS**（变体模板 11210 字 vs 基准 13192，输出不同、残留占位符 ∅；锚 `tests/evidence/pc-ui-a-variant.html`），轨道 U1–U14 全 PASS、RC=0（轨道 R 5 项为「判据需修订」定性留痕，不参与 RC）；② `miniprogram-ui-spec.md` §1.9.4 A4′ 行、§9.1 D7 行已对齐为 PASS（v1.1.0，2026-11-23 修订记录）；`tests/INDEX.md` A11 本已 PASS。 |
| 关联 | `tests/verify_pc_ui.py` U11、`tests/evidence/pc-ui-a-variant.html`、`docs/design/form2-ui-implementation-plan.md` §七 v0.1.0 修订记录。 |

### TD-04 · `project.config.json` 由开发者工具回写导致反复变脏（v1.0.6 · 2026-12-05）

| 项 | 内容 |
|---|---|
| 状态 | **CLOSED**（2026-12-05 接受并登记口径；判定为「工具行为」而非「业务改动」，不再逐轮纠偏） |
| 事实 | `miniprogram/project.config.json` 自 2026-11-20 18:59 起长期处于 `M` 状态（`docs/handoff/evidence/cloudbase-20261120/repo-state.txt` 第 23 行有抓取记录）；2026-12-05 的差异仅为 `"cloudfunctionRoot": "./cloudfunctions/"` → `"cloudfunctions/"`，属等价写法。 |
| 成因 | 微信开发者工具打开工程时整份改写该文件并做路径规范化；`.gitignore` 只排除 `project.private.config.json`，public 版无任何屏障，故每轮开工具即可能变脏。旁证：`.workbuddy/audit/ide-project-config-autowrite-20261112.json` 为该文件当时形态的快照（不含 `cloudfunctionRoot`）。该快照只能证明「11-12 时点该字段缺失」，不足以证明「每次整份重写」，成因按工具行为定性、不升格为事实。 |
| 影响 | 不改变 T1 判据（`cloudfunctionRoot` 非空即可）；不影响 11 道门禁；仅制造「看起来像未提交业务改动」的噪声，历史上已被误读为待处理残件。 |
| 收口条件 | 明确处置口径：**接受 IDE 写法入仓**，把路径写法差异视为工具产物、不作为业务改动评审；`cloudfunctionRoot` 只保留「非空」判据，不校验 `./` 前缀。 |
| 收口证据 | 2026-12-05 接受 `"cloudfunctions/"` 写法入库（`git diff` 仅该一行）；本条目为口径登记处，MUST NOT 在别处另立副本。 |
| 关联 | `.gitignore`（`miniprogram/project.private.config.json` 已排除）、`docs/design/cloudbase-agent-execution-plan.md` T1 判据、`tests/verify_form2_ui.py`。 |

## 二·补、形态② plan 越界项回迁登记（v1.0.3 · 2026-11-12）

> 触发：ben 发令「未完成而且非形态②前端 UI 落地实现边界内的项，记录至各自所归属台账，并清理/订正 plan」。下表逐项给出**归属真值源**与处置；各载体原条目已有登记，本文**只持指针、不复制条目、不重复登记**（防双源，见 §四）。

| # | 越界项（未完成 · 非形态②边界内） | 归属真值源 | 既有登记位置 | 处置 |
|---|---|---|---|---|
| E1 | 引擎真值源迁仓（决策项 6 / 阶段 2） | `INSTANCE.md §四` | 第 3 项「须另立 ADR，不在本阶段」；另见 `docs/P0-CLOSEOUT-EVIDENCE.md §五`「决策项 2/5/6/7 延后」 | 从 plan 闸门表清出；回各自载体，MUST NOT 在 plan 登记为闸门 |
| E2 | 小程序实现归属（决策项 7） | `INSTANCE.md §四` / `miniprogram-ui-spec.md` §九 D2 | 第 2 项「E4 小程序归属…待裁定」；D2 行 | 同上；plan 仅保留「工程落点依裁定结果」一句指针 |
| E3 | 云函数包落点 | `miniprogram-ui-spec.md` §九 | D2 行 | 从 plan 闸门表清出 |
| E4 | 云端 AI 调用来源（D3） | `miniprogram-ui-spec.md` §九 / `concept-model.md` | D3 行（须走允许来源） | 从 plan 闸门表清出 |
| E5 | 合规四份 draft 取证回填 | `docs/P0-CLOSEOUT-EVIDENCE.md` §五 | 「四份 draft 取证回填｜待前置」行 | 从 plan 闸门表与「前置」行清出 |
| E6 | D7 形态① A4′ 双模板状态漂移 | `miniprogram-ui-spec.md` §9.1 / `tests/INDEX.md` | D7「待补」行 / A11 已 PASS | 从 plan S1 清出；另立 **TD-03**（见 §二），因属未完成且需订正的存量漂移 |
| E7 | 交付 / 发布裁定、许可与全称占位 | `docs/decisions/ADR-001-license-posture.md`、`CHANGELOG.md` `### Deferred` | 公开切换 runbook / Deferred 两项 | 从 plan S4 清出；S4 只保留「数据接入切换（契约不变）」 |
| E8 | TD-02 A 窗产物形态债务 | 本文 | TD-02 条目 | 从 plan 风险表清出（该项已明示「与形态②实现无关」），不在 plan 重复出现 |

> **判定口径**：G0（PC 端收口）虽属形态①，但**已完成**，不满足「未完成」条件，作为承接前提保留在 plan，不计入越界回迁。D1 映射规则与开发环境 / 渲染引擎选定**直接决定九宫格 UI 能否开工**，属边界内前置，保留为 G1 / G2。

## 三、管理层同步状态（通道已关闭 · v1.0.1 澄清 / v1.0.2 订正）

> **v1.0.1 澄清（2026-11-11，ben 裁定）**：`work-mgmt` 已执行退役归档。v1.0.0 依据用户级 `work-mgmt-discipline.mdc` §1.6 第 2 条判「管理层 `risks` 侧未同步＝偏差，待补录」并给出经 `work-mgmt-create-task` Skill 落库的补录路径，**该判定与整条补录路径一并作废**：前提通道已不存在，不得向已退役系统补录，也不再构成偏差。原判定保留于此以存演进轨迹，MUST NOT 静默改写历史结论。

> **v1.0.2 补充（2026-11-12，ben 澄清）**：`work-mgmt` 是父仓 `~/.workbuddy` 下的**嵌套独立 Git 子仓**，状态为**退役冻结**（`FROZEN / RETIRED`），**非物理归档**；父仓已完成提交更新。上段 v1.0.1 的「退役归档」为当时措辞，按本次澄清应读作「退役冻结」，**原段保留不回改**以存演进轨迹。

| 侧 | 状态 | 说明 |
|---|---|---|
| 项目侧（本文） | **已登记** | TD-01 / TD-02 / TD-03 / TD-04 已落盘并纳入 K2 索引（TD-01～TD-03 于 2026-11-23、TD-04 于 2026-12-05 全 CLOSED），是本项目技术债务的**唯一登记处**。 |
| 管理层 `risks` 侧 | **不适用（通道已关闭）** | `work-mgmt` 退役冻结 → 双向强一致要求失去承载体；本文改为**项目侧单通道维护**，不再产生同步偏差，也不设补录动作。 |

**已核实的 git 证据（2026-11-12 实跑）**：

| 对象 | 命令 | 输出 |
|---|---|---|
| 子仓冻结提交 | `git -C ~/.workbuddy/work-mgmt log -1 --oneline` | `f768d97 chore(retire): 冻结并标记 work-mgmt 项目退役（职能切换并入 KS）`；改动 `RETIRED.md`（新增 21 行）/ `README.md` / `INSTANCE.md` |
| 冻结标记 | `~/.workbuddy/work-mgmt/RETIRED.md` | `FROZEN / RETIRED`；明示「未硬删除、未跨仓移动、未物理归档」；冻结日期 2026-11-11 |
| 父仓提交更新 | `git -C ~/.workbuddy log -1 --oneline` + `status --short` | `425e1ff feat(governance): 接入纳管范围闸与 pre-commit 钩子，收录决策档案与技术债务台账`；工作树干净 |
| 子仓关系 | `git -C ~/.workbuddy submodule status`；`.gitignore` | `submodule status` 空输出（**非 git submodule**）；`.gitignore` 第 9–18 行「子仓清单 · 唯一真源」登记 `work-mgmt/`，各自有版本历史、父仓不接管 |

**对 v1.0.1 观测差异的解释**：v1.0.1 记「目录仍在、README / INSTANCE 仍写持续运营、规则索引仍列活跃、`_archive/` 无归档目录」，其成因是**冻结只追加标记、不移动不删除**（`RETIRED.md` 第 20 行），且配套规则与索引按第 17 行「同步冻结」而非从索引移除；并非归档动作遗漏。**该观测不构成待办**。

**物理归档口径**：`RETIRED.md` 第 21 行把物理归档 / 硬删除 / 跨仓移动 / 公开发布列为「人工闸保留项（本次未执行）」，须 ben 单独授权。本台账 MUST NOT 把该项读作本仓待办、MUST NOT 代执行；**上一轮给出的「归档到 `_archive/20261111-work-mgmt-retired/`」建议路径作废**（与冻结设计冲突）。本仓亦 MUST NOT 改写用户级 `rules/INDEX.md` 或该子仓任一文件。

**历史陈述处置**：`ADR-002` §五、`CHANGELOG.md` v1.0.0 条目、`tests/evidence-pointer-audit.md` 中 `work-mgmt` / `work-mgmt-create-task` 作为「仓外消费方」的记载，属历史陈述与语义比对证据，按「历史陈述不改写」纪律**不回改**；其退役状态只由本节的治理口径声明承载，MUST NOT 在第三处另立副本。

## 四、与其它待办载体的边界（防双源）

| 载体 | 作用域 | 是否并入本文 |
|---|---|---|
| `CHANGELOG.md` `### Deferred` | 许可选择、GFICP 全称占位等决策延后 | 否 |
| `docs/P0-CLOSEOUT-EVIDENCE.md` §五「剩余清单」 | P0 闭口复核的剩余项与前置缺口 | 否 |
| `INSTANCE.md` §四「待裁定项」 | 实例化蓝图的决策项（含决策项 6 / 7） | 否 |
| `docs/design/miniprogram-ui-spec.md` §九「待裁定与边界」 | 形态②规格的 D1 / D2 / D3 | 否 |
| `docs/design/form2-ui-implementation-plan.md` | 形态②落地实现计划 v0.2.0（已边界净化；非边界内项见 §二·补） | 否 |

> 上表仅声明边界，MUST NOT 在本文复制各载体条目。新增债务一律登记到本文；各载体原条目仍由各自真值源维护。

## 五、维护约定

- 状态机：`OPEN` → `IN_PROGRESS` → `CLOSED`；状态变更 MUST 附收口证据（命令 / 输出 / 文件路径），MUST NOT 静默改状态。
- 债务关闭时按**项目侧单通道**复核收口证据（命令 / 输出 / 路径）；`work-mgmt` 已退役冻结（`FROZEN / RETIRED`），MUST NOT 再向该系统补录或复核「管理层 `risks` 侧」（见 §三）。
- 本文新增 / 移除条目不影响 `docs/INDEX.md` 计数（计数只按 `.md` 文件数），但条目数变化 MUST 在 §二与结论前置同步。
- 形态② plan 边界净化产生的越界项按 §二·补 回各自真值源；本文只登记**尚无归属载体或需订正的未完成项**（如 TD-03），MUST NOT 复制各载体原条目，也 MUST NOT 把已有归属的回迁项重复记为新债务。
- 章节引用写「（见 §x.x）」，MUST NOT 写「（§数字）」。

## 六、修订记录

| 版本 | 日期 | 变更 |
|---|---|---|
| 1.0.6 | 2026-12-05 | **新增 TD-04**（`project.config.json` 由开发者工具回写导致反复变脏）并以「接受 IDE 写法入仓 + 口径登记」CLOSED；§一 结论前置与 §三 项目侧登记行同步为 4 项。 |
| 1.0.5 | 2026-11-23 | **TD-01 收口**：渲染留痕站立规则落 `tests/evidence-manifest.md` §五（variables JSON＋命令留会话目录、清单登记、仓内锚点可复跑口径、缺失降档）；TD-01 置 CLOSED，A 窗历史 JSON 永久缺失的降档注记保留。三项债务至此全 CLOSED。 |
| 1.0.4 | 2026-11-23 | **存量收口（OQ14 方案 A，ben 裁定一次清完）**：TD-02 标注「旧契约合规／新契约 RC=2」并 CLOSED（快照保全未改，仓内无副本，合规锚点 `tests/evidence/pc-ui-a.html`）；TD-03 复跑 `verify_pc_ui.py` U11 PASS、规格 §9.1 D7 与 §1.9.4 A4′ 对齐后 CLOSED（证据见各条目收口证据行）。TD-01 仍 OPEN。§结论前置状态计数同步；`miniprogram-ui-spec.md` 升 v1.1.0。 |
| 1.0.0 | 2026-11-11 | 初版：登记 TD-01（data JSON 留存 / 审计置信度边界）与 TD-02（A 窗产物形态与新契约不一致）；附管理层 `risks` 侧未同步的偏差声明与补录路径。 |
| 1.0.1 | 2026-11-11 | **澄清订正（ben 裁定 `work-mgmt` 退役归档）**：§三 管理层同步由「未同步＝偏差、待补录」改判为「通道关闭、不适用」，撤销 `work-mgmt-create-task` 整条补录路径；保留 v1.0.0 原结论与作废依据不静默改写；补文件系统观测边界与历史陈述处置；§五 维护约定同步改为单通道。 |
| 1.0.2 | 2026-11-12 | **补充订正（ben 澄清：已退役冻结、`work-mgmt` 为子仓、父仓已提交更新）**：§三 用实跑 git 证据（`f768d97` / `RETIRED.md` / `425e1ff` / `.gitignore` 子仓清单）替换 v1.0.1 的「未见归档痕迹」待办式观测；v1.0.1「退役归档」措辞标注应读作「退役冻结」，原段保留不回改；上一轮物理归档建议路径作废；§五 与 K2 索引描述同步。 |
| 1.0.3 | 2026-11-12 | **形态② plan 边界净化（ben 发令）**：新增 TD-03（D7 形态①验收状态漂移）；新增 §二·补「越界项回迁登记」E1–E8，逐项给出归属真值源与既有登记位置，只持指针不复制条目；§一 结论前置与 §五 维护约定同步；配套把 `form2-ui-implementation-plan.md` 清为 v0.2.0 纯边界内版本。 |
