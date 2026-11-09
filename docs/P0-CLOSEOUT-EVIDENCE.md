---
title: P0 闭口复核证据包（M-03 / M-04 / M-06 / M-07）
id: fuzzy-input-grid-p0-closeout-evidence
type: report
asset_class: doc
domain: asset-governance
status: active
level: v1.0
version: 1.1.0
language: zh-CN
owner: ben
updated_at: 2026-11-09
tags: [P0, 复核, 证据包, lint, 同质性扫描, 取证, 核验清单]
---

# P0 闭口复核证据包

> **结论前置**：四项复核已在真实仓实跑。① 全仓 lint 摸底 **RC=0**（0 ERROR / 17 WARN），WARN 不计入退出码，K1 达标口径已闭合；② 错误计数字符串在本仓 **零命中**，裸数字 60 行全部定性为误报，跨文件对账已闭合（见 §2.3 订正版）；③ 判「无 / 不存在」类 4 条结论已配命令与输出，其中 2 条属历史动作、当前不可复现，已标注边界；④ 3 份补充资产已纳入版本。本仓**无远程**（`git remote -v` 空输出），不接远程、不 push 为**既定事实**，不是待办。
>
> **v1.1.0 订正说明**：v1.0.0 的 §2.3「方案文档与历史日志无落点、无法对账」结论**作废**——根因是扫描范围漏了 WorkBuddy 会话目录。订正保留原结论的形成原因与纠正依据，不静默改写（可追溯与可审计）。G1 已按 B 收口、G2 口径已采纳。
>
> **范围声明**：本文件是复核结论的**目标产出物**（会被引证于 G2 状态改判与 P2/P3 发令），非过程性资产。K0 准入闸初次按 `evidence` 意图判「疑似过程性」属启发式误报，按 FESM §8.1 三要件重裁为 `evaluation` 后放行：生成目的为裁决依据、消费对象为人类读者、收口后仍需回溯。

## 一、M-03 全仓 lint（判据来源、分列、逐份豁免）

### 1.1 判据来源（原 P-03 疑点闭合）

- 工具：`~/.workbuddy/skills/doc-md-governance/scripts/lint.py`，默认 `--profile auto`（按 frontmatter `type` 判档）。
- **WARN 与 RC 的关系：WARN / INFO 不计入退出码，仅 ERROR 使 RC ≠ 0。** 判据落点 `governance-profiles.md` §四：tier2 文档缺 frontmatter 记 WARN；`_archive/` 命中 `draft` 档直接跳过 frontmatter 校验。
- 实测：全仓 17 份存量 `.md` → **0 ERROR / 17 WARN / RC=0**。原示例文本只报「三份社区文件 WARN」，实际另有 9 份迁移存量文档同为 WARN，属覆盖口径遗漏，此处补全。

### 1.2 WARN / ERROR 分列（17 份存量 md 摸底）

| 级别 | 条数 | 分布 |
|---|---|---|
| ERROR | **0** | — |
| WARN · 缺 YAML frontmatter | 12 | 根 `README.md` / `CHANGELOG.md` / `CONTRIBUTING.md` 3 份；`docs/` 迁移存量 9 份 |
| WARN · 双编号残留 | 2 | `docs/design/concept-model.md`、`docs/research/context-analysis-2026-08-26.md` |
| WARN · 未用 RFC 2119 关键词 | 1 | `docs/design/concept-model.md` |
| WARN · 结论前置建议 | 2 | `docs/research/external/ext-benchmark-fix-priority-eval.md`、`...-selfsearch.md` |
| INFO | 14 | 12 条「未识别文档类型按 report 宽松档」+ 2 条 `_archive/` draft 跳过 |

### 1.3 逐份豁免留痕

| 组 | 份数 | 豁免理由 | 依据 |
|---|---|---|---|
| 根 README / CHANGELOG / CONTRIBUTING | 3 | 刻意不加 YAML frontmatter：GitHub 渲染会把 YAML 块显示在首屏，属交付形态取舍 | 示例文本既定口径；WARN 不影响 RC，实测确认 |
| `docs/` 迁移存量文档 | 9 | 正文与 frontmatter 保持原样；P3 仅给 `research/external/` 4 篇补文首真值源指针（正文零改动，逐篇校验），其余不动。P0 `CMP_DIFF=0` 为迁移时点历史结论，此后不适用于这 4 篇 | 存量豁免：不补 frontmatter、不改正文 |
| 内容类 WARN（双编号 / RFC 2119 / 结论前置） | 5 条 / 4 份 | 存量文档书写风格，非本轮新建资产 | 不在本轮整改范围 |
| `_archive/20260630-engine-history/` | 2 | `draft` 档自动跳过 frontmatter 校验 | 治层路径命中规则，非豁免 |

### 1.4 正式复跑

所有文件定稿后的全仓 lint 复跑命令与 RC 记录于交付汇报与当日工作日志；本文件不预写未验证数值（过程不落盘 / 结果产物化 P5）。复跑命令：

```bash
python ~/.workbuddy/skills/doc-md-governance/scripts/lint.py $(find . -name "*.md" -not -path "./.git/*")
```

## 二、M-04 同质性漂移扫描（逐处定性 + 对账）

### 2.1 精确检索式：零命中

| 检索式 | 命中 | 判定 |
|---|---|---|
| `迁移 15`、`13+2`、`MIT 默认`、`13 文件`、`15 个`、`基线 13` | **0** | 仓内无该错误计数残留 |

**阳性对照（防静默失效）**：同一工具链以 `UNLICENSED|ADR-001-license-posture` 检索 → **9 处命中**（`package.json:5`、`CHANGELOG.md:12`、`README.md:25`、`NOTICE:10`、`ADR-001:3`、`ADR-001:18`、`INSTANCE.md:27`、`INSTANCE.md:47`、`docs/INDEX.md:25`）。工具链正常，精确检索式的零命中为真实零命中，非检索式失效。

### 2.2 裸数字检索式：`15|13|MIT 默认` → 60 行 / 14 文件，逐处定性

| 类别 | 代表位置 | 命中规模 | 定性 |
|---|---|---|---|
| 日期 / 时间戳 | `docs/research/c5-eval-item-C.md:6`（`2026-07-15`）、`tests/fixtures/gficp-dashiju-vars.json:3`（`2026-07-15`）、`...-priority-eval.md:4`（`00:17`） | 约 20 行 | **误报**：日期值，非计数 |
| CSS 尺寸 / 颜色 / padding 常量 | `tests/fixtures/gficp-block5-test.html:42`（`font-size: 13px`）、`gficp-v4-reflection-test.html:28`（`font-size: 15px`） | 约 35 行 | **误报**：样式常量，非计数 |
| 本轮 K2 台账计数 | `docs/INDEX.md:36,40,41,42`（数字 13） | 4 行 | **误报**：本轮索引条目数，非历史错误计数 |
| 章节号 / 引文 / 历史沿革 | `docs/research/context-analysis-2026-08-26.md:10,20,39,48,52,146,147,148,190` | 约 10 行 | **误报**：叙述性编号 |
| 含「迁移 / 基线 / 文件计数」语义 | — | **0 行** | 无真违规 |

**结论**：仓内无同质性漂移；60 行命中全部定性为误报，无一需回改。

### 2.3 对账结论（已闭合 · 2026-11-09 订正）

示例文本所称「历史日志第 8 行『MIT 默认 / 13 文件』」与「方案 §3.4 计数 15」**在本仓均无落点**（此句限定仓内范围，表述正确，保留）：

- **历史日志** `C:/Users/ben/WorkBuddy/20260328024359/.workbuddy/memory/2026-11-07.md` 真实存在（64 行 / 13,529 B）：第 8 行＝11-07 旧口径「LICENSE(MIT 默认) / 13 文件迁入」；**第 57 行已写「历史日志漂移说明」**——旧口径已被裁定覆盖、append-only 不回改、当前真值以方案 §四（决策 7 项）与 §3.4（19 文件）为准。
- **初始化方案** `C:/Users/ben/WorkBuddy/20260328024359/docs/gficp-repo-init-plan-2026-11-07.md` 真实存在（575 行 / 46,362 B）：§3.5 在 235 行、§3.8 在 491 行、§3.8.4 的 5 步 runbook 在 530–541 行；§3.4 计数已订正为 19。
- v1.0.0 判「无法对账」的**根因是扫描范围错误**：漏扫 `C:/Users/ben/WorkBuddy/20260328024359/`（双窗口 cwd 不同所致），非资产缺失。全盘内容扫描曾因目录规模超时中止，当时未作「绝对不存在」断言，此处据实订正。

→ **跨文件对账已完成**：第 57 行漂移说明与方案 §3.4 计数 19、§四决策 7 项一致；旧口径属已被覆盖的历史记录，按 append-only 不回改，无真违规。仓内零漂移结论不受影响。
→ **仓内 §3.8 引用悬空仍成立且已收口**：方案文档确实不在 D 盘仓内；G1 按 B 把 README / ADR-001 的 §3.8 引用改指仓内 ADR-001，5 步 runbook 内联进该 ADR。两件事分开处理，不因找到落点否认悬空。

## 三、M-06 判「无 / 不存在」取证清单

| # | 结论 | 命令 | 实测输出 | 当前可复现性 |
|---|---|---|---|---|
| 1 | 无远程 | `git remote -v` | 空输出，RC=0 | ✅ 可复现 |
| 2 | 无 `LICENSE` 文件 | `git ls-files` → 末段精确等于 `LICENSE` | `EXACT_LICENSE_FILES 0` | ✅ 可复现 |
| 2b | **精度修正** | `git ls-files` → 子串 `license` | `LICENSE_MATCHES 1` → `docs/decisions/ADR-001-license-posture.md` | ✅ 证明「无任何 LICENSE」若按子串判定**不成立**；结论 MUST 限定为「无精确名 `LICENSE` 的许可文件」 |
| 3 | 19 源文件 `MISS=0` | 当前替代：`git ls-files \| wc -l` | `TRACKED=27` = 7 必备 + 19 迁移 + 1 manifest | ⚠️ **历史动作不可复现**（迁移前源文件状态已消失）；当前可核的仅总数与分解一致 |
| 4 | 目标路径未占用 | `git rev-parse --show-toplevel`；`git rev-list --count HEAD` | `D:/03_Softwares/Portable/fuzzy-input-grid`；`1` | ⚠️ **历史动作不可复现**；当前可核的是「该路径仅此一仓、单 root-commit、无混占」 |
| 5 | 提交内 ADR 含修正后字段 | `git show HEAD:docs/decisions/ADR-001-license-posture.md \| head -12` | frontmatter 含 `domain/level/language/owner/tags` | ✅ 可复现 |
| 6 | 许可字段 | `git show HEAD:package.json` | `LICENSE_FIELD UNLICENSED PRIVATE True` | ✅ 可复现 |

**边界声明**：#3 / #4 是建仓前的时点检查，当前无法重跑；上表以「当前可核替代证据」标注，不冒充原检查复现。此即原 P-08「判无类结论缺检索范围」的闭合方式。

## 四、M-07 核验清单与最终闭环

### 4.1 三项结果可核验证（提交前时点）

| 项 | 结果 | 证据锚点 |
|---|---|---|
| 提交内含修正后 ADR | ✅ 成立 | `git show HEAD:...ADR-001...` → 见 §三 #5 |
| 工作树干净 | ❌ **当时已改变** | 本轮新增 `INSTANCE.md`、`docs/INDEX.md`、本文件 → `git status --short` 出现未跟踪项；原始「干净」仅对 `7fffd02` 提交当时成立 |
| 无远程 | ✅ 成立 | `git remote -v` 空 → 见 §三 #1 |

**收口状态**：3 份补充资产与引用修订已于本轮提交纳入版本，工作树恢复干净。本仓无远程，不接远程、不 push 为既定事实；上表为提交前核验时点记录，不回改。

### 4.2 核验列升级（命令名 → 命令 + 输出片段 / 路径）

| 原核验项 | 升级后可独立打开的锚点 |
|---|---|
| `git init -b main` | `git log --oneline` → `7fffd02 chore: initialize fuzzy-input-grid repository (license deferred per ADR-001)` |
| `find` 输出（11 目录） | `git ls-files` → 27 条路径；空目录未入库（git 不跟踪空目录） |
| 逐文件 `python` 解码 | `INSTANCE.md`、`docs/INDEX.md` 中文 UTF-8 解码 OK |
| `cmp -s`（19 项字节比对） | 历史动作；当前替代 `git ls-files \| wc -l` = 27 + 7/19/1 分解 |
| `git log`、工作树空 | `git rev-list --count HEAD` = 1；`git show --shortstat 7fffd02` → `27 files changed, 2787 insertions(+)` |
| `2787 insertions` | `git show --stat --oneline 7fffd02`（已实跑，逐文件 stat 可重放） |
| K2 索引 | `find docs -name "*.md" \| wc -l` 与索引台账条目数比对 |

### 4.3 本轮交付物（可独立打开）

| 文件 | 对应事项 | 入库状态 |
|---|---|---|
| `INSTANCE.md` | M-01 主体、G2 口径 | 已纳入版本（hash 见 `git log`） |
| `docs/INDEX.md` | M-02（K2 索引） | 已纳入版本 |
| `docs/P0-CLOSEOUT-EVIDENCE.md` | M-03 / 04 / 06 / 07 | 已纳入版本 |
| `.workbuddy/memory/2026-11-09.md` | M-05（append-only 日志） | 被 `.gitignore` 忽略，禁入库 |

## 五、剩余清单（按「无远程」重算 · 2026-11-09）

> **重算口径**：远程仓库不存在，`push` 待办已按减法指令删除。「无远程」是 `git remote -v` 实测的**既定事实**，不计入待办、不构成外部副作用闸；其余项全部不依赖远程，且**均不阻塞** P2 收口。

| 项 | 类型 | 状态 / 判据 |
|---|---|---|
| P2 · 四份合规文档 | 本轮执行 | **已完成**：四份已落盘；取证缺口以 16 处显式占位标注，未编造备案页面当期口径。实测交付物 24 份 md lint RC=0 / 0 ERROR，四份均 `[OK]` |
| K2 · 索引补登 | 强制卡点（③ 必备） | **已完成**：`docs/INDEX.md` 由 14 条补至 18 条；实测 `docs/` 下 18 份 md / 18 条 / 悬空 0 / 未登记 0 |
| G1 · §3.8 引用收口 | 已完成 | 按 B：方案文档不迁仓；README / ADR-001 共 3 处引用改指仓内 ADR-001，5 步 runbook 内联；方案 §3.5 已补 3b 持指针注记 |
| G2 · 状态改判口径 | 已采纳 | 「P0 已完成（`7fffd02`）；条件闭口（里程碑 1.1）……收口后转完全闭口」已写入 `INSTANCE.md` §五 |
| P3 · 指针标注 / 目录树 / 全仓链接校验 | P3 | **已完成**：README 补目录树 + 21 条仓内链接（悬空 0）、`engine/README.md` 指针入库、external 四篇文首真值源标注；仓外初始化方案按 G1-B 不代改，仓内以 `docs/INDEX.md` 为状态源 |
| `AGENTS.md`（SHOULD） | P3 | 未生成，不阻塞 |
| 决策项 2 / 5 / 6 / 7 | 延后 | 全称、源清理、阶段 2、小程序归属，不阻塞 |
| 四份 draft 取证回填 | 待前置 | 2026-11-09 已联网取证官方公开文档并部分回填 `filing.md`；**备案页面当期提示**（登录态）仍缺，其余三份缺口属部署决策 / 平台当期口径，联网不覆盖。完成判据不降低 |

**③ 其他必备事项**：P2 轮为 K2 索引补登、CHANGELOG 登记、`INSTANCE.md` 边界行与日志留痕，均为既有文件的增量修订（「未新建额外资产」仅对 P2 轮成立）；**P3 轮**另新建 `engine/README.md`，用于让空目录入库、消除 `engine/` 指针悬空，属 P3 范围内的指针资产，非过程性产物。

## 六、修订记录

| 版本 | 日期 | 变更 |
|---|---|---|
| 1.0.0 | 2026-11-09 | P0 复核证据包初版（M-03/04/06/07） |
| 1.1.0 | 2026-11-09 | **订正 §2.3**：方案文档与历史日志真实落点为 WorkBuddy 会话目录，v1.0.0「无落点 / 无法对账」结论作废并保留成因；对账闭合，仓内 §3.8 悬空引用另按 G1-B 收口。同步订正结论前置、§4.1 / §4.3 / §五 的提交与闸口状态。 |
