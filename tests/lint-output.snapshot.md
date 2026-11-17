# lint 输出快照（由 tests/lint_docs.py 生成，勿手改）

RESULT: RC=0 / 0 ERROR / 0 WARN

## NOTES
- 扫描 .md 资产 49 份
- L01 frontmatter 12 字段检查完成；存量豁免 14 份：CHANGELOG.md(Keep a Changelog 格式), CONTRIBUTING.md(仓根贡献纪律文件，按仓内约定无 frontmatter), README.md(仓根入口文件，按仓内约定无 frontmatter), docs/compliance/SUBMISSION-TEXT-CHECKLIST.md(P0 迁移存量（四份缺口判据真值源），正文与 frontmatter 不改), docs/decisions/ADR-001-license-posture.md(P1 既有决策档，缺 asset_class/version，属存量不回改), docs/design/gficp-abstraction-model.md(D 类迁移存量报告，frontmatter 不改), docs/research/c5-eval-item-C.md(docs/research 迁移存量), docs/research/context-analysis-2026-08-26.md(docs/research 迁移存量), docs/research/external/ext-benchmark-fix-adjudication-eval.md(docs/research 迁移存量), docs/research/external/ext-benchmark-fix-priority-eval.md(docs/research 迁移存量), docs/research/external/ext-benchmark-fix-retrieval-eval.md(docs/research 迁移存量), docs/research/external/ext-benchmark-fix-selfsearch.md(docs/research 迁移存量), docs/research/gficp-search-benchmark.md(docs/research 迁移存量), docs/research/gficp-search-eval.md(docs/research 迁移存量)
- L02 治理范围命中 0（要求 0）；存量豁免 9 处：docs/design/concept-model.md:32, docs/design/concept-model.md:41, docs/design/concept-model.md:46, docs/design/concept-model.md:54, docs/design/concept-model.md:63, docs/design/concept-model.md:67, docs/design/concept-model.md:76, docs/research/context-analysis-2026-08-26.md:57, docs/research/context-analysis-2026-08-26.md:165
- L02 存量豁免理由: concept-model.md → 8 处（§数字）为存量正文，按 D 类约定不回改; context-analysis-2026-08-26.md → 2 处为历史正文，按 D 类约定不回改
- L03 K2 声明=43 实测=43 表行=43
- L04 fixtures 实测 6 HTML + 1 JSON
- L05 §2.1 限定句存在
- L06 悬空链接 0
- L07 必备资产齐备 11/11
- L08 过程性资产检查完成

## ERRORS
- (none)

## WARNS
- (none)

## 口径声明
- 原 `lint.py` 不在仓内，「17 WARN 基线」不可复现、已按 ADR-002 §二 D5 作废。
- 本快照只依赖仓内文件与 Python 标准库，第三方执行 `python tests/lint_docs.py --snapshot` 应得到逐字相同结果。
