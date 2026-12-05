# Contributing

个人自用阶段暂不接受外部贡献。分支模型：trunk-based（`main`）；提交规范：Conventional Commits。

## 纪律
- 评估 ≠ 自动修改（R9）：改本体须显式授权。
- **提交策略＝事件驱动自动提交（2026-11-12 ben 发令）**：`commit` 属机器可裁事项，一轮修订收口即提交，无须逐次发令、无人工审批闸。**本仓已非 local-only**：`origin` 指向 `https://github.com/hi-iben/fuzzy-input-grid.git`（2026-12-05 复核订正；原「本仓 local-only（`git remote -v` 空输出）」表述作废）。人工闸四项正向清单保留——push／硬删（git 历史重写、递归删除）／跨仓移动／公开发布，触及以上 MUST 停止并附明确理由呈报；**push 尤须与 commit 分离，不得随提交流程自动执行**。**方向裁定与最终决定权仍归 ben**（形态②入口一次闸），MUST NOT 与提交动作混称；依据 `local-git-toolchain` 纯净规则 `commit-event-driven-no-gate`。
- 过程性资产用 `_` 前缀或入 `_archive/`，不留活跃目录 > 1 工作日。
- **章节引用只写「（见 §x.x）」**，MUST NOT 写「（§数字）」——该写法已连续 3 轮触发 lint 双编号告警，本条为根因治理约束。
- **提交前门禁（commit-gate）**：MUST 跑 `python tests/lint_docs.py --snapshot`（期望 RC=0 / 0 ERROR / 0 WARN）、`python tests/verify_pc_ui.py`（期望轨道 U 全 PASS、轨道 R 的 FAIL 全部定性、RC=0）、`python tests/verify_form2_ui.py`（期望 F2-FAIL=0 / RC=0）、`python tests/verify_form2_data_path.py`（期望 D-FAIL=0 / RC=0，形态②数据路径 D1–D11）与 `python tests/verify_form2_e2e.py`（期望 E-FAIL=0 / RC=0，设备侧 4 项机器可证层 E1–E12）与 `python tests/verify_form2_input.py`（期望 I-FAIL=0 / RC=0，输入页四态 I1–I6＋视觉 token S1–S3）与 `python tests/verify_form2_api.py`（期望 A-FAIL=0 / RC=0，M7 直连 API key 注入/零泄露/契约符合性 A1–A5）与 `python tests/verify_fr16.py`（期望 FR16-FAIL=0 / RC=0，FR-16 异步审批六块承重墙 F1–F7）与 `python tests/verify_upload_e2e.py`（期望 U-FAIL=0 / RC=0，S6 上传后 E2E 可执行部分 U1–U6；物理上传/真机 4 项属人工验收、非闸）与 `python tests/verify_cloudfunction_bundle.py`（期望 BUNDLE-FAIL=0 / RC=0，云函数自包含 vendor 与真源一致＋9 卡契约运行；部署前 MUST 先跑 `node scripts/sync-cloudfunction-deps.js`）与 `python tests/spec/spec_gate.py`（规格骨架／变异／状态一致性闸）；十一者任一失败不得提交。另 SHOULD 跑平台 `doc-md-governance/scripts/lint.py` 并声明其 18 WARN 存量口径（与仓内 lint 不同，MUST NOT 混称）。存量豁免清单在 `tests/lint_docs.py` 内显式登记，MUST NOT 通过扩大豁免来消除告警。
- **绑定实例 FIG-001（`local-git-toolchain` 执行工具链契约）**：钩子随仓版本化于 `tests/hooks/`（`pre-commit`／`commit-msg`／`post-commit` 三件），经 `core.hooksPath=tests/hooks` 接线；闸脚本 `tests/precommit_gate.py` 四形态——`--mode full`（**`git add` 前 MUST 主动跑**，跑 11 道门禁并写全功能闸账作为预跑凭据）、`--hook`（pre-commit 自动执行，只读：预跑强制校验＋staged 快照陈旧＋派生/源分离＋形态②回归）、`--commit-msg <file>`（commit-msg 自动执行：Conventional Commits 校验，不合规即拒绝提交）、`--post`（post-commit 自动执行：提交后自检 Conventional／暂存清空）。闸账与钩子留痕均落 `.workbuddy/audit/`（不入版本控制，防自净成环）；钩子均为薄壳、异常 fail-loud。安装事实登记于 `local-git-toolchain/references/rules/hook-installation-registry.jsonl` 的 `FIG-001` 行。
- **远端兜底（CI）**：`.github/workflows/commit-gate.yml` 在 push／PR 到 `main` 时复刻同一入口 `python tests/precommit_gate.py --mode full`。第 2 道 `verify_pc_ui` 验证的是**仓外平台 Skill 目录**，CI 与新克隆必然不可达，故 CI 侧置 `FIG_PCUI_SKILL_OPTIONAL=1`，该道以 `SKIP`（RC=3）呈现并记入闸账 `skipped` 字段——**含 `skipped` 的闸账不作本机预跑凭据**（`prerun_ok` 显式排除），本机全量 11 道的要求不因此放松。CI 另设一步「跑闸后工作区必须干净」，用以守 lint 快照与 `governance/status.json` 的写盘幂等。
- **远端门禁边界（2026-12-06）**：本仓为免费个人私有仓，GitHub branch protection／rulesets 的 API 均返回 403（须升级 Pro 或公开仓），**平台级分支保护暂不可配**。CI 侧由 `tests/ci_soft_gate.py` 提供补偿层：PR 标题 Conventional Commits 校验（不合规即阻断）、门禁关键路径变更 `::warning::` 留痕、直接 push 写入 job summary；正则复用 `precommit_gate.CC_RE`（单一真源），不扩 11 道闸清单、不替代本机钩子链。若日后计划升级或公开仓，MUST 以平台分支保护为主、本补偿层降为双保险，并同步修订本条。

## 外部贡献与版权归属（公开预备保留条款）
本仓库当前无开源许可。若未来接受外部贡献，每位贡献者须在首次贡献时确认：其贡献的版权
（或在无许可阶段的全部相关权利）以书面方式让与/授权给本仓维护者 ben，使维护者可在未来
以单一许可（如 MIT）统一再许可全部代码。此条款用于避免「多版权人导致无法单方切换许可」
（choosealicense.com/no-license 明示风险）。公开切换时若采用 CLA/DCO，本段替换为对应链接。
