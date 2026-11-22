---
title: 验证证据清单（M-08：每个数字 → 命令 + 输出锚）
id: fig-evidence-manifest
type: report
asset_class: doc
domain: asset-governance
status: active
level: v1.0
version: 1.1.0
language: zh-CN
owner: ben
updated_at: 2026-11-23
tags: [证据, 口径声明, M-08, 可复跑]
---

# 验证证据清单（M-08）

> **结论前置**：本轮所有对外数字均可指到**可独立打开的命令与输出锚**；无「仅凭结论」项。口径差异全部显式声明，不混称。术语订正：**「归档后重建」**（非「硬删」）；清空原目录是**中间态**，最终态为「归档 6 件 + 活跃 8 件」。

## 一、数字 → 命令 → 输出锚

| # | 数字 / 结论 | 复跑命令 | 输出锚 |
|---|---|---|---|
| 1 | 归档 6 原件 **61,302 B**（旧结论 60,202 为加法错误，差 1,100 B） | `powershell: (Get-ChildItem $arc -Recurse -File \| ? Name -ne '_MANIFEST.md' \| Measure-Object Length -Sum).Sum` | `_archive/20261110-gficp-grid-retired/_MANIFEST.md` §一（逐项 19156+11348+4727+15409+2876+7786=61302）；本轮命令输出 `61302` |
| 2 | 新 Skill **8 件** | `Get-ChildItem C:\Users\ben\.workbuddy\skills\foggy-requirement-disambiguator -Recurse -File` | `SKILL.md`(7692) / `contract.json`(2978) / `template.html`(7486) / `render.py`(4967) / `verify.py`(6215) / `README.md`(2746) / `examples/variables-example.json`(3735) / `examples/render-example.html`(9963) |
| 3 | 两份 HTML **7944 / 7918 字符**，**9963 / 9885 字节** | `python tests/verify_pc_ui.py` | 落盘产物 **`tests/evidence/pc-ui-a.html`(9963 B)** / **`tests/evidence/pc-ui-b.html`(9885 B)**；明细 `tests/evidence-a1-a7.md` A4/U4 行。旧总结「7944/7924 字节」为**字符数误标为字节数且末位笔误**，已订正 |
| 4 | Skill 自检 **12/12 PASS** | `cd ~/.workbuddy/skills/foggy-requirement-disambiguator; python verify.py` | `RESULT: 12/12 PASS, RC=0`；口径：**Skill 内部自检，不代判仓内 A1–A7** |
| 5 | 仓内 A1–A7 双轨：轨道 R **5 FAIL 全定性**、轨道 U **11/11 PASS RC=0** | `python tests/verify_pc_ui.py` | `tests/evidence-a1-a7.md`（由命令生成）；R 的 A1/A2/A3/A5/A7 FAIL 全标「判据需修订」，**A2/A3/A5 未标已完成** |
| 6 | 仓内 lint **0 ERROR / 0 WARN** | `python tests/lint_docs.py --snapshot` | `tests/lint-output.snapshot.md`；口径：**仓内自建最小 lint**（L01–L08，含 14 份存量豁免清单） |
| 7 | 平台 lint **0 ERROR / 18 WARN**（**37 份 md**；M-08 执行前基线为 31 份） | `python C:\Users\ben\.workbuddy\skills\doc-md-governance\scripts\lint.py --profile auto <36 md>` | `tests/platform-lint-output.txt`（完整输出）；口径：**平台 `doc-md-governance`**，与 #6 不同，MUST NOT 混称。中途曾出现 19 WARN（新增 `evidence-a1-a7.md` 缺 frontmatter），已补元数据并复跑回 18 |
| 8 | 归档回滚 dry-run 4 项前置全通过、Σ=61302 | `_MANIFEST.md` §三 Dry-run 命令 | 本轮输出 `LiveExists=True, BackupDirFree=True, ArchiveComplete=True, SixOriginals=6, SumBytes=61302`；**未实际回滚**，活跃目录根层仍 6 文件 |
| 9 | A 类 **6 处**指针已标注、0 处改指 | `Select-String -Path engine\README.md,README.md,INSTANCE.md,docs\design\concept-model.md -Pattern 'pc-ui/1.0\|pc-ui-contract.md'` | `docs/design/asset-pointer-inventory.md` §二 + `tests/evidence-pointer-audit.md` |
| 10 | 三消费方语义比对 **2 兼容 + 1 措辞差异已对齐、0 需改指** | `tests/evidence-pointer-audit.md` §二（逐文件定位 `foggy-requirement-disambiguator` 行 + 关键词差集） | 同文件；差异项「越权阻断」已在新 `SKILL.md` Step 0 补回原词，复测差集 ∅ |
| 11 | 6 份 fixtures HTML + 1 份 JSON，不在运行时链路 | `python tests/verify_pc_ui.py`（U6） | 渲染器源码无 `tests/fixtures` 读取；规格 §一声明「规划与实现参考」 |
| 12 | 全仓唯一现行 `schema_version=pc-ui/1.0` | `grep -r 'schema_version' docs/design/pc-ui-contract.md tests/ ../foggy-requirement-disambiguator/contract.json`；旧 `pc-grid/1.0` 仅在 `_archive/20261110-pc-grid-v070/`（标 superseded）与修订记录中出现 | `ADR-002` §五 A.2 换版表 |

## 二、S10「断言写错非渲染器缺陷」的原始失败输出（P-08 补证）

锚文件：`tests/evidence/s10-original-failure.txt`（本轮复现输出）。

```
--- S10 ORIGINAL ASSERTION (v1 初版，全文查裸标签) ---
assert_expr = "(\"<script>\" not in o and \"&lt;script&gt;\" in o ...)"
template_has_script_block = True
output_has_script_block  = True
=> FAIL 原因：模板自带 <script> 交互块，全文搜 "<script>" 恒为真，与注入值无关
--- CELL-C1 CONTENT (证明渲染器确实转义) ---
'&lt;script&gt;alert(1)&lt;/script&gt; &amp; &quot;q&quot; &#x27;s&#x27; &lt;b&gt;b&lt;/b&gt;'
--- FIX DIFF ---
OLD: return ("<script>" not in o and "&lt;script&gt;" in o ...)
NEW: cell = re.search(r'id="C_A1"[^>]*>(.*?)</div>', o, re.S); return ("<script>alert(1)</script>" not in cell and ...)
```

定性：**断言口径错误（检查全文而非目标格位）**，渲染器转义行为本身正确。修正后 S10 PASS，`verify.py` 12/12。

## 三、口径声明（P-09 / P-10 修正）

| 项 | 订正后表述 |
|---|---|
| 动作 | **「归档后重建」**，不是「硬删」；旧版 6 件保留在归档目录，可回滚 |
| 边界 | **最终态**＝归档 6 件 + 活跃 8 件；「原路径 Test-Path=False」是**中间态**，不作最终边界 |
| lint | 仓内 `lint_docs.py` 0/0；平台 lint 0 ERROR / 18 WARN，两者口径不同，分别标注 |
| 消费方 | 路径层零悬空 **且** 语义层已逐文件比对（2 兼容 + 1 已对齐 + 0 需改指） |
| 基准层级 | 6 份 HTML＝结构逆向来源 / 规划与实现参考；规格真值源＝`docs/design/pc-ui-contract.md` |
| 验收 | 仓内 A1–A7 双轨为准；Skill 自带 12/12 仅作自检 |

## 四、引用关系

- 上位：`docs/decisions/ADR-002-pc-skill-asset-placement.md` §五、`docs/design/pc-ui-contract.md`。
- 同类互引：`tests/evidence-a1-a7.md`、`tests/evidence-pointer-audit.md`、`tests/INDEX.md`。

## 五、形态①渲染留痕纪律（TD-01，2026-11-23 收口）

> 本节是 TD-01 收口后生效的**站立规则**（非历史记录）；与形态① `SKILL.md` §一「渲染产物护栏」配套：产物 HTML / variables JSON 不进项目仓，但必须在会话工作目录留痕、可复核。

| 项 | 规则 |
|---|---|
| 适用对象 | 对外形态①渲染：`render.py` 出 HTML 交付物的每次会话渲染（不含仓内验收脚本自跑的锚点生成，见下「仓内锚点」行）。 |
| 留痕件 | ① 该次渲染的 `variables.json`（输入全量键值）；② 实际执行的 `render.py --data … --template … --output …` 命令文本。二者 MUST 一并落在当前 WorkBuddy 会话目录（**非项目仓**），不随临时文件清理。 |
| 清单登记 | 每次外部渲染后，在本清单 §一 补一行：输入 JSON 路径 ／ 复跑命令 ／ 输出锚（HTML 路径）；缺输入或命令任一项，该行不成立为可复核证据。 |
| 仓内锚点 | `tests/evidence/pc-ui-a.html`、`pc-ui-b.html`、`pc-ui-a-variant.html` 由 `python tests/verify_pc_ui.py` 内部 fixture（样例数据 `examples/variables-example.json` 与脚本内变体数据）生成，输入在脚本/技能样例内、仓内可复跑，不依赖外部临时 JSON。 |
| 复核口径 | 后续审计先查该次渲染的 JSON＋命令是否在场；缺失即按**降档置信度**处理（仅核验产物与静态契约，不声称过程可复现）。 |
| 历史注记 | A 窗 2026-11-11 那次渲染的 variables JSON 已清理、**永久不可恢复**；降档置信度仅适用该次审计，不外延到后续渲染。 |
