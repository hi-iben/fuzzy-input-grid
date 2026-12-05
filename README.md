# fuzzy-input-grid

> **结论前置（一句话定位）**：承载模糊输入澄清协议（{{GFICP_FULL_NAME_TBD}}）规格、回归资产与多载体实例化（Skill / 微信小程序）的 Docs-as-Code 开发项目仓；当前为**公开可见**、未授予许可、远程单仓（`origin` 指向 GitHub）阶段。公开仅为启用分支保护，不改变许可姿态（见 §License）。
> 缩写全称待 ben 裁定，此处为占位；裁定后本行与 [CHANGELOG.md](CHANGELOG.md) 同步更新（单一事实源）。

## Status

公开可见 / 未授予许可阶段（2026-12-06 仓库转 public 以启用 `main` 分支保护；许可姿态不变，见 §License）。形态① 运行时资产位于**技能目录域** `~/.workbuddy/skills/foggy-requirement-disambiguator/`（D6 已裁定留壳换芯、原位重建），本仓 [engine/](engine/) 只持指针、不承载实现。PC 端唯一现行契约 **`pc-ui/2.0`**（33 键、`FALLBACK_OPTIONS`、单格互斥、fail-closed），**字段真源在运行时 `contract.json`**；仓内 [docs/design/pc-ui-contract.md](docs/design/pc-ui-contract.md) 是规格镜像/决策记录（D1 选 A 已收口，2026-11-18）。落点与换版决策见 [ADR-002](docs/decisions/ADR-002-pc-skill-asset-placement.md) §五，指针清单见 [docs/design/asset-pointer-inventory.md](docs/design/asset-pointer-inventory.md)，验收与证据见 [tests/INDEX.md](tests/INDEX.md)。本仓为远程单仓，`origin` 指向 `https://github.com/hi-iben/fuzzy-input-grid.git`；闭口状态见 [INSTANCE.md](INSTANCE.md) §五。

## Quick start

CLI `gficp` 为预留名（子命令 `gficp render` 对位 render.py）；当前以 Docs-as-Code + fixtures 为主，无运行时依赖。

## 目录树

```text
fuzzy-input-grid/
├── INSTANCE.md              实例化蓝图（PFA）+ 闭口状态
├── README.md / CHANGELOG.md / CONTRIBUTING.md / NOTICE / package.json
├── docs/
│   ├── INDEX.md             K2 资产索引（docs/ 唯一入口，29 条）
│   ├── decisions/           ADR-001 许可姿态 + ADR-002 形态①落点决策
│   ├── design/              引擎抽象模型 + 概念模型 + 小程序 UI 规范 + pc-ui 契约 + 指针台账 + 人机边界框架/实例化/审计/MVP
│   ├── research/            对标评估、工作区史、external/ 历程档案
│   └── compliance/          小程序合规四份文档（已落位，均为 draft）
├── engine/                  引擎真值源指针（本目录仅持指针，不含实现）
├── miniprogram/             形态②小程序工程（gfig-ui/2.0）：9 卡浏览 / normalize / 本地样例
├── tests/                   INDEX.md 台账 + 形态① A1–A7 双轨 + 形态② REQ 验收 + lint + 证据锚
└── _archive/                过程性资产归档位
```

## Asset map

- [docs/INDEX.md](docs/INDEX.md) — `docs/` 全部资产索引（K2 唯一入口）
- [INSTANCE.md](INSTANCE.md) — 实例化蓝图、真值源落点、待裁定项
- [docs/design/](docs/design/) — 引擎抽象模型 + 项目概念模型 + [miniprogram-ui-spec.md](docs/design/miniprogram-ui-spec.md)（v0.9.0，四层解耦唯一真源）
- [docs/design/pc-ui-contract.md](docs/design/pc-ui-contract.md) — `pc-ui/2.0` 规格镜像/决策记录（33 键、五区块、单格互斥、`FALLBACK_OPTIONS`、fail-closed；**字段真源＝运行时 `contract.json`**）
- [docs/design/asset-pointer-inventory.md](docs/design/asset-pointer-inventory.md) — 真值源指针全量台账（实测 12 处）
- [docs/decisions/ADR-002-pc-skill-asset-placement.md](docs/decisions/ADR-002-pc-skill-asset-placement.md) — 形态① 落点与可复现验证夹具决策
- [docs/research/](docs/research/) — 对标评估与工作区史；`external/` 四篇为**历程档案**，真值源见各篇文首指针
- [docs/compliance/](docs/compliance/) — 小程序合规（四份已落位，取证缺口见各篇占位）：
  - [SUBMISSION-TEXT-CHECKLIST.md](docs/compliance/SUBMISSION-TEXT-CHECKLIST.md) — 报名与提审文本覆盖度判据真值源
  - [filing.md](docs/compliance/filing.md) — 备案文本 · 结构模板与取证台账
  - [privacy.md](docs/compliance/privacy.md) — 用户隐私保护指引 · 字段清单模板
  - [ai-category.md](docs/compliance/ai-category.md) — AI 类目专属文本 · 落地模板草案
  - [submission.md](docs/compliance/submission.md) — 提审交付文本 · 字段写法与自检清单
- [docs/decisions/ADR-001-license-posture.md](docs/decisions/ADR-001-license-posture.md) — 许可决策与公开切换 runbook 的**仓内唯一权威源**
- [engine/](engine/) — 引擎真值源指针（不含实现）
- [tests/INDEX.md](tests/INDEX.md) — 验证与证据台账：A1–A7＋M-09 双轨验收 / lint 快照 / 平台 lint 输出 / 产物锚 / 指针对账
- [tests/fixtures/](tests/fixtures/) — **6 份硬编码 HTML 成品页 + 1 份 30 键变量 JSON**（结构逆向来源 / 规划与实现参考，不进运行时链路）
- [_archive/](_archive/) — 过程性资产归档位
- [CONTRIBUTING.md](CONTRIBUTING.md) — 贡献纪律与版权归属保留条款

> 目录树与链接仅指向仓内真实路径；空目录 `engine/` 由 `engine/README.md` 入库，避免指针悬空（P3 收口）。

## License

当前**未授予任何开源许可**，保留全部权利（All rights reserved）；这是有意暂缓的许可决策，不是遗漏。详见 [NOTICE](NOTICE) 与 [docs/decisions/ADR-001-license-posture.md](docs/decisions/ADR-001-license-posture.md)。
仓库于 2026-12-06 转为 GitHub public 可见（目的：启用 `main` 分支保护与 CI 门禁），**这不等于授予开源许可**——公开可见与许可授予是两个独立决策，后者仍按 ADR-001 暂缓。未来若授予许可，条款将在此段声明并补 `LICENSE` 文件，另立 ADR-002；本仓结构、文档与配置已按「公开预备」预留，切换无需大规模返工。切换步骤见 [ADR-001](docs/decisions/ADR-001-license-posture.md) §公开切换 runbook（仓内唯一权威源）。
