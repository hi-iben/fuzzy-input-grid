# fuzzy-input-grid

> 一句话定位：承载模糊输入澄清协议（{{GFICP_FULL_NAME_TBD}}）规格、回归资产与多载体实例化（Skill / 微信小程序）的开发项目仓。
> 缩写全称待 ben 裁定，此处为占位；裁定后本行与 CHANGELOG 同步更新（单一事实源）。

## Status

私有 / 未授予许可阶段。引擎真值源位于 `~/.workbuddy/skills/gficp-grid/`（本仓 `engine/` 初始化期持指针）。

## Quick start

CLI `gficp` 为预留名（子命令 `gficp render` 对位 render.py）；当前以 Docs-as-Code + fixtures 为主，无运行时依赖。

## Asset map

- `docs/design/` 引擎抽象模型 + 项目概念模型
- `docs/research/` 对标评估与工作区史
- `docs/compliance/` 小程序报名与提审文本清单
- `docs/decisions/` ADR（L4 演进治理载体）
- `tests/fixtures/` 5 个演进 HTML + dashiju 渲染对
- `_archive/` 过程性资产归档位

## License

当前**未授予任何开源许可**，保留全部权利（All rights reserved）；这是有意暂缓的许可决策，不是遗漏。详见 `NOTICE` 与 `docs/decisions/ADR-001-license-posture.md`。
未来公开时许可条款将在此段声明并补 `LICENSE` 文件；本仓结构、文档与配置已按「公开预备」预留，切换无需大规模返工。切换步骤见 `docs/decisions/ADR-001-license-posture.md` §公开切换 runbook（仓内唯一权威源）。
