---
title: CloudBase 全链路 Agent 执行方案（小程序开发·测试·上传·部署）
id: fig-cloudbase-agent-execution-plan
type: spec
asset_class: doc
domain: devops
status: active
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-19
tags: [CloudBase, 微信小程序, 自动化测试, 上传, 部署, Agent执行, 工具参考]
---

# CloudBase 全链路 Agent 执行方案（小程序开发·测试·上传·部署）

> **结论前置**：对「物理上传需微信 IDE GUI、Agent 无法执行」的修正——**部分失效**。实测探查：CloudBase MCP 已具备云函数创建/更新代码/调用/发布/灰度、声明式部署（plan→build→apply）、静态托管、存储、云 API 调用等完整工具链，**云函数上传与部署 Agent 可直接完成**；小程序**前端代码包上传/提审**才依赖微信开发者工具（IDE）GUI。当前真实阻塞不是工具能力，而是**账号/环境授权缺失**（实测 `queryEnv/list` 返回 `user not exist`）——这是前置依赖，须 ben 完成账号授权，不属闸、不属人工验收。

## 一、探查结论（边界与范围修正）

| 项 | 原判断（上轮） | 实测现状 | 修正 |
|---|---|---|---|
| 云函数上传/部署 | 「需 IDE GUI，Agent 无法执行」 | MCP `manageFunctions`（createFunction／updateFunctionCode／invokeFunction／publishVersion／updateFunctionAliasConfig）、`deployPlan`→`deployBuild`→`deployApply` 全具备 | **Agent 可直接执行**（account 授权后） |
| 云端回归/E2E | 「人工现场」 | `invokeFunction`＋`queryFunctions`／`queryLogs` 可程序化验证 | **Agent 可执行** |
| 小程序前端包上传/提审 | 笼统归「人工验收」 | 依赖微信 IDE GUI／CLI 登录态，本仓无 IDE 服务端口证据 | **保留人工/半自动**（IDE 服务端口开后可用自动化脚本批量驱动） |
| 账号/环境授权 | 未识别 | 实测 `queryEnv/list`→`user not exist`（两地域） | **前置依赖，非闸非验收**：ben 须先授权账号/环境 |
| FR-16 异步审批 | 已实现（`governance/approval-store.js`） | 上传属不可逆动作，仍须走审批链 | **不变**：上传执行前 MUST 经 FR-16 审批，工具能力与审批纪律并存 |

**规范方向**：Agent 可执行性按「工具能力×凭证可得性×不可逆审批」三要素判定，不按「是否需 GUI」一刀切；人工只剩 IDE 真机动作与账号授权，二者均不计入闸数。

## 二、工具参考（按能力分层）

| 层 | 工具/Skill | 用途 | 调用要点 |
|---|---|---|---|
| 环境探测 | `mcp__cloudbase__queryEnv` | 列环境／详情／域名／用量／监控 | action=list/info/domains/usage/metrics；账号级凭据支持 region |
| 云函数写入 | `mcp__cloudbase__manageFunctions` | createFunction／updateFunctionCode／invokeFunction／publishVersion／灰度别名／定时触发器 | `functionRootPath` 传 `cloudfunctions` 目录绝对路径（非函数子目录）；删除类要 `confirm=true` |
| 云函数只读 | `mcp__cloudbase__queryFunctions` | 列函数／查配置／部署状态／日志 | `getFunctionDeployStatus` 轮询到 succeeded/failed，不得 running 就结束 |
| 声明式部署 | `deployPlan`→`deployBuild`→`deployApply` | 预演→构建→上传（database→functions→app→hosting→gateway） | 先 plan 看 `buildHint.artifactReady`；apply 要 `confirm=true`；破坏性迁移另要 `confirmDestructive=true` |
| 管控面/依赖资源 | `mcp__cloudbase__callCloudApi` | CreateEnv／DescribeEnvs／CreateFunction／域名等 Action | **先读接口索引** docs.cloudbase.net/ai/cloudbase-ai-toolkit/api-reference.md；region 走顶层参数 |
| 存储 | `queryStorage`／`manageStorage` | 文件列表／临时链接／上传下载 | 静态资源放存储、勿打进函数包（包体积硬限） |
| 小程序开发框架 | `@skill:wechat-miniprogram` | WXML/WXSS/组件/云开发/生命周期 | 只问概念直答；实现按包内知识 |
| 自动化测试 | `@skill:weapp-automated-testing` | 启动 IDE／导航／点击／截图／控制台 | **批处理**：一个 Python 脚本用 `WeappTestRunner` 批量跑，一次 `python` 调用；前置需 IDE 服务端口 9420 开启 |
| 全栈编程 | `@skill:dev-expert-pro`／`@skill:dev-expert` | 实现／根因调试／审查／重构／测试 | 继承既有授权；外部部署按目标授权执行 |

## 二·补 实测评测记录（2026-11-19 17:47，含用户提供的 envId）

| 步骤 | 工具/命令 | 结果 |
|---|---|---|
| 账号登录态 | `auth(status)` | `READY`／`credential_scope=account`／`current_region=ap-shanghai`——**登录已通** |
| 环境列表 | `auth(status).env_candidates` | `total=0`、`current_env_id=null`、`env_status=NONE`——**当前账号下零环境** |
| 用户给定 envId 详情 | `queryEnv(info, envId=prod-yourproject-d1edkf3f389a566)` | `env not found in list`——云端拒绝 |
| 绑定环境 | `auth(set_env, envId=同)` | 表面 `ENV_READY`，但注明「未在探测地域确认，按唯一 ID 直绑」 |
| 绑定后实访 | `queryFunctions(listFunctions)` | 仍 `env not found in list`——**直绑无效，账号无权访问该环境** |
| CLI | `which tcb` | 可用（`/c/Users/ben/.workbuddy/binaries/node/cli-connector-packages/tcb`） |
| 自动化依赖 | `npm ls -g miniprogram-automator` | 未安装（empty）——须 `npm i -g miniprogram-automator` |

**结论**：用户提供的 `envId`（prod-yourproject-d1edkf3f389a566，声称上海/生效中/到期 2027-05-12）**不属于当前 MCP 已登录账号**——工具链、CLI、登录态都正常，唯一阻塞是**账号-环境归属/授权**。Agent 无法凭空取得他人环境权限；须 ben 用**拥有该环境的腾讯云账号**完成授权（或确认 envId 是否属当前登录账号）。这是前置依赖，非闸、非人工验收。

## 三、前置依赖（ben 须先完成，非闸）

1. **腾讯云账号/环境授权（硬阻塞）**：实测当前账号零环境、给定 envId 无权访问；须让 MCP 登录账号与 envId 所属账号一致（`auth(start_auth)` 换账号，或 `login_by_api_key` 用该环境 API Key），或确认 envId 填错。未解除前所有云端写操作不可执行。
2. **模型 API key**：`FIG_API_KEY`（及 `FIG_API_ENDPOINT`）——E2E 全绿后注入，MUST NOT 硬编码/进日志；若走云函数服务端调用混元，额度在服务端消耗、来源合规（长文本 §1.3 约束）。
3. **FR-16 审批**：上传是不可逆动作，执行前须经 `governance/approval-store.js` 审批链（propose→approve→revalidate→commit）；本方案只准备，不跳过审批。
4. **IDE 服务端口＋automator**：前端代码包上传/真机交互需微信开发者工具开服务端口 9420；`miniprogram-automator` 当前未装，须 `npm i -g miniprogram-automator`。长文本「automator 全权无需人工」的前提是这两项已就绪。

## 四、执行顺序（Agent 可执行的全部步骤）

0. **（阻塞中）** `auth(status)` 确认账号-环境归属；当前 `env_candidates.total=0`、给定 envId 直绑后实访仍 `env not found`——须 ben 解除依赖 1 后继续。
1. `queryEnv(action=list, region=ap-shanghai)` 确认环境可见；CLI 等价语法 `tcb env list`（空格，非冒号）；不可见→停在依赖 1，报告阻塞。
2. 准备部署配置：为 `miniprogram/cloudfunctions/generate` 建立 `cloudbaserc`（声明 functions/hosting），先 `deployPlan` 预演。
3. 云函数上传：`manageFunctions(updateFunctionCode)` 用 `functionRootPath=<abs>/miniprogram/cloudfunctions`，或 `deployApply(only=['functions'], confirm=true, yes=true)`；CLI 等价 `tcb fn deploy generate`（空格语法）。
4. 云端回归：`invokeFunction` 调 `generate`，`queryFunctions/queryLogs` 取结果，比对 `gfig-ui/2.0`（复用 `verify_upload_e2e.py` U1/U2）；CLI 等价 `tcb fn log generate`。
5. 静态托管（如适用）：`deployBuild`→`deployPlan`→`deployApply(only=['hosting'])`；CLI 等价 `tcb hosting deploy ./dist -e <envId>`。
6. 前端包上传/真机调试（仅内测、不提审不发布）：先 `npm i -g miniprogram-automator`＋开 IDE 服务端口 9420，再用 `weapp-automated-testing` 批量脚本；人只做扫码登录与点「预览/真机调试」（一次性、非闸）。
7. 全程受 FR-16 审批约束；任何删除/覆盖走 `confirm=true` 且先 plan；回滚＝重部署上一版本产物。

## 五、与两闸不变量的关系

- 本方案**不新增闸**：账号授权＝前置依赖、IDE 登录＝现场动作、FR-16 审批＝异步动作，三者均非裁决闸。
- 闸1（入口）已冻结、闸2（全量完成 Agent 可执行任务）已达成；本方案是**闸2 达成后的部署执行手段**，不改变闸数。
- 「人工验收」仍非闸：真机 4 项、物理上传按钮、key 注入都是执行动作，不是裁决。

## 六、边界声明

- 本方案是**工具参考与执行路径**，不擅自执行上传/部署（不可逆动作须 FR-16 审批＋ben 授权）。
- 实测授权缺失是真实阻塞，Agent 不得绕过；报告后等待 ben 完成账号授权。
- 机制真源＝`human-out-of-loop-tripartite-contract.md`；FR-16 实现＝`governance/approval-store.js`；本项目 plan 状态＝`form2-ui-implementation-plan.md` §9.11/§9.12。
