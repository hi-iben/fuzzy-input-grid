---
title: CloudBase 全链路 Agent 执行方案（小程序开发·测试·上传·部署）
id: fig-cloudbase-agent-execution-plan
type: spec
asset_class: doc
domain: devops
status: active
level: v1.2
version: 1.2.0
language: zh-CN
owner: ben
updated_at: 2026-11-19
tags: [CloudBase, 微信小程序, 自动化测试, 上传, 部署, Agent执行, 工具参考]
---

# CloudBase 全链路 Agent 执行方案（小程序开发·测试·上传·部署）

> **结论前置（v1.1.0，2026-11-19 二次实测订正）**：「账号/环境授权阻塞」判断**推翻**——用户补齐 envId＋两枚凭据后实测：① 环境级 `JWT`（aud＝该 envId、`is_system_admin=true`）对**业务 HTTP 网关鉴权通过**（`auth/v1/signin` 返回业务参数错误、`/v1/functions/generate` 返回 `FUNCTIONS_NOT_FOUND` 而非 401）；② 先前 MCP/CLI 的 `env not found` 是**管控面（DescribeEnvInfo）对 API Key 的权限边界**，非环境不存在。**环境真实可达、凭据有效**。剩余真实前置只剩两项：用 `tcb login --cloudbase-api-key` 走对账号上下文（须能覆盖管控面）、装 `miniprogram-automator`；前端包上传/真机调试仍需 IDE GUI 一次性动作。工具链能力（云函数 MCP 部署＋业务网关 HTTP API）已全备。

> **历史结论（v1.0.0，已被上段推翻，保留作审计留痕）**：对「物理上传需微信 IDE GUI、Agent 无法执行」的修正——**部分失效**。实测探查：CloudBase MCP 已具备云函数创建/更新代码/调用/发布/灰度、声明式部署（plan→build→apply）、静态托管、存储、云 API 调用等完整工具链，**云函数上传与部署 Agent 可直接完成**；小程序**前端代码包上传/提审**才依赖微信开发者工具（IDE）GUI。当时误判真实阻塞为「账号/环境授权缺失」（`queryEnv/list` 返回 `user not exist`），现由 v1.1.0 订正为「管控面 API Key 权限边界，业务网关可达」。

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

### 二·补2 二次实测（2026-11-19 19:22，用户提供密钥＋文档链接后）

**本地资产**（凭据零泄露：仅记路径/形态，不记内容）：
| 文件 | 形态 | 指纹/元数据 |
|---|---|---|
| `D:/03_Softwares/Portable/private.wxf8cafcbd1b29d45e.key` | 小程序代码上传私钥 | 1679 B，sha256 前12位 `8209c1d07e1f` |
| `D:/03_Softwares/Portable/prod-yourproject.md` | 环境 API Key（AAQ9 开头） | sha256 前12位 `188d7802ca14` |
| `D:/03_Softwares/Portable/prod-yourproject-d.md` | JWT（aud＝envId，`platform=ApiKey`，`is_system_admin=true`） | sha256 前12位 `bf13100d81b3` |

**链接梳理**（6 条，支撑结论）：
| 链接 | 关键结论 |
|---|---|
| `docs.cloudbase.net/.../ide-setup/workbuddy` | WorkBuddy 内置连接器；**只有环境级 API Key 无扫码账号时改用 CLI `tcb login --cloudbase-api-key <key> -e <envId>`** |
| `docs.cloudbase.net/.../tutorials/workbuddy-miniprogram` | 全流程：建项目→建集合→写云函数→部署→`wx.cloud.callFunction`→IDE 预览；云函数部署由工具自动完成 |
| `docs.cloudbase.net/http-api/basic/overview` | 业务网关域名 `https://{envId}.api.tcloudbasegateway.com`；鉴权 `Authorization: Bearer <token>`；**只调文档列明的路径，不试探网关** |
| `developers.weixin.qq.com/.../wxcloud/basis/getting-started` | 微信云开发：免鉴权、云函数天然鉴权、环境共享；前端 `wx.cloud.init({env})` |
| `developers.weixin.qq.com/.../wxcloudrun/src/guide/cli/` | 云托管 CLI `@wxcloud/cli`：`wxcloud login -a <appid> -k <私钥>`、`run:deploy`、`run:rollback`、`storage:upload`——**需微信云托管控制台生成的 CLI 密钥（与本仓 .key 用途不同）** |
| `https://your-envId.api.tcloudbasegateway.com/auth/v1/signin` | HTTP API 登录入口占位（实测 400 参数错误＝网关可达） |

**实测判定链**（关键，推翻上一轮结论）：
| 探测 | 结果 | 判定 |
|---|---|---|
| `tcb login --cloudbase-api-key <AAQ9> -e <envId>` | `authenticated=true` | CLI 登录成功 |
| `tcb env list --json` | `data=[]`，`NO_ENV_IN_REGION` | 环境级 Key 看不到账号全量列表（正常） |
| `tcb fn list -e <envId>` | `env not found in list`（管控面 DescribeEnvInfo） | **管控面对 API Key 拒绝**，非环境不存在 |
| `tcb env info -e <envId>` | `Env Not Exists In Your Account`（DescribeBillingInfo） | 同上，计费管控面拒绝 |
| HTTP 网关 + AAQ9 Bearer | `401 INVALID_CREDENTIALS` | 该 Key（prod-yourproject.md）对业务网关无效 |
| HTTP 网关 + JWT Bearer + `/v1/functions` | `404 page not found` | 鉴权通过，路径未文档化（列表接口不存在） |
| HTTP 网关 + JWT Bearer + `/auth/v1/signin` | `400 INVALID_ARGUMENT`（业务参数错误） | **网关可达** |
| HTTP 网关 + JWT Bearer + `/v1/functions/generate` | `404 FUNCTIONS_NOT_FOUND` | **鉴权通过**，该环境暂无 generate 函数 |

**结论订正**：上一轮「envId 不属于账号、Agent 无法访问」**错误**——真相是**双平面**：管控面（MCP/CLI env 系列）对 API Key 拒绝，业务网关（HTTP API）对 JWT Key 鉴权通过。环境真实存在且可达；Agent 可经业务网关执行云函数调用/数据库/存储等操作。管控面部署能力（MCP manageFunctions）仍需账号级登录（`auth/start_auth` 扫码或换账号），属**操作通道选择**，非阻塞、非闸。

## 三、前置依赖（ben 须先完成，非闸）

1. **操作通道选择（原「硬阻塞」已解除）**：环境经业务网关实测可达（JWT Key 鉴权通过），管控面 API Key 拒绝属权限边界。两条通道：① **业务网关 HTTP API**（JWT Bearer）——已可用，做云函数调用/数据库/存储/认证；② **管控面 MCP/CLI 部署**（manageFunctions/deployApply）——须账号级登录（`auth(start_auth)` 扫码或 `tcb login --flow web`），ben 一次性注入。按操作类型选通道，不是阻塞。
2. **模型 API key**：`FIG_API_KEY`（及 `FIG_API_ENDPOINT`）——E2E 全绿后注入，MUST NOT 硬编码/进日志；若走云函数服务端调用混元，额度在服务端消耗、来源合规（长文本 §1.3 约束）。
3. **FR-16 审批**：上传是不可逆动作，执行前须经 `governance/approval-store.js` 审批链（propose→approve→revalidate→commit）；本方案只准备，不跳过审批。
4. **IDE 服务端口＋automator**：前端代码包上传/真机交互需微信开发者工具开服务端口 9420；`miniprogram-automator` 当前未装，须 `npm i -g miniprogram-automator`。长文本「automator 全权无需人工」的前提是这两项已就绪。

## 四、执行顺序（Agent 可执行的全部步骤）

0. **（已通过）** 连通性验证：JWT Bearer 打业务网关 `auth/v1/signin` 得 400 业务错误、`/v1/functions/generate` 得 `FUNCTIONS_NOT_FOUND`——网关可达且鉴权通过；管控面用账号级登录后再操作部署。
1. 通道选择：业务网关操作（函数调/数据/存储/认证）用 HTTP API（JWT Bearer）；云函数**部署**用 MCP `manageFunctions`／CLI `tcb fn deploy`（须账号级登录，或走 `deployApply`）；CLI 语法 `tcb env list`（空格，非冒号）。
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
- 实测环境经业务网关可达、JWT Key 有效（v1.1.0 订正）；管控面部署须账号级登录，属通道选择非阻塞；Agent 不擅自绕过 FR-16/审批执行不可逆动作。
- 凭据（私钥/API Key/JWT）只登记路径与指纹，MUST NOT 回显内容；登录命令中的 key 从文件读取、输出脱敏。
- 机制真源＝`human-out-of-loop-tripartite-contract.md`；FR-16 实现＝`governance/approval-store.js`；本项目 plan 状态＝`form2-ui-implementation-plan.md` §9.11/§9.12。

## 七、人工实操指南（2026-11-19，仅 3 项，逐步骤）

> 前 6 节所有可自动工作已由 Agent 完成（含只读实测成功、云函数自包含改造）。以下 3 项**必须人手**，因为分别需要：桌面授权（系统 UAC）、微信扫码（人的账号）、IDE GUI 开关。每项给出命令/点击路径、预期输出、下一步、常见错误处理。完成后把结果告诉 Agent，Agent 立即接着跑部署与回归。

### 7.1 授权 WorkBuddy 虚拟桌面（为让 Agent 操作 IDE GUI）
**为什么**：Agent 需在隔离桌面点开微信开发者工具的服务端口，首次使用需一次性系统授权。
**步骤**：
1. 看对话输入框上方「请求协助」卡片 → 点「去授权」。
2. 系统 UAC 确认框 → 点「是」（允许 WorkBuddy 创建虚拟桌面）。
3. 若弹出「创建 WorkBuddy 虚拟桌面」要求电脑登录密码 → 输入一次本机登录密码。
4. 若提示需重启 → 点提供的重启按钮，重启后回 WorkBuddy 发任意消息（如「继续」），无需再授权。
**预期输出**：Agent 侧 `gui_permission_status` 返回 `all_granted:true`／`setup_state:ready`。
**下一步**：回复「已授权」，Agent 自动开启 IDE 服务端口。
**错误处理**：卡片没出现→刷新对话重发；UAC 点否→重新触发一次；`requires_reboot`→必须重启一次，不能跳过。

### 7.2 微信开发者工具扫码登录（管控面部署身份）
**为什么**：云函数部署走腾讯云管控面，环境 API Key 仅业务网关有效（`env not found in list`）；须账号级登录。微信 IDE 登录后其 CLI 可代做云函数部署。
**步骤**：
1. 本机已装微信开发者工具：`D:\03_Softwares\微信web开发者工具\`。
2. 打开该程序 → 首次会显示二维码 → 用你自己的微信扫码 → 在手机点「确认登录」。
3. 登录后确认该微信号是小程序 `wxf8cafcbd1b29d45e` 的开发者/管理员（否则无部署权限）。
4. 打开项目：`文件 → 导入项目`，目录选 `D:\03_Softwares\Portable\fuzzy-input-grid\miniprogram`，AppID 自动识别为 `wxf8cafcbd1b29d45e`。
**预期输出**：IDE 主界面左下显示你的微信头像/昵称，项目正常编译无红错。
**下一步**：回复「已登录」，Agent 用 CLI 部署。
**错误处理**：扫码后仍提示未登录→检查网络与微信版本；提示无权限→让小程序管理员在微信公众平台把你加为开发者；编译红错→截图发 Agent。

### 7.3 开启 IDE 服务端口（让 Agent 能用 CLI 部署/上传）
**为什么**：CLI 报 `IDE service port disabled`；开启后 `cli cloud functions deploy`、上传、预览才可脚本化。
**步骤**：
1. 微信开发者工具 → 右上角「设置」→「安全设置」。
2. 找到「服务端口」（Service Port）→ 把开关打开（ON）。
3. 若弹出确认→点「确认开启」。
**预期输出**：安全设置里服务端口显示为已开启；CLI 执行 `cli.bat islogin --project <项目路径>` 不再报 `service port disabled`。
**下一步**：回复「端口已开」，Agent 执行部署。
**错误处理**：找不到「安全设置」→确认 IDE 版本（本机 libVersion 3.17.6）；开了仍报错→完全退出 IDE 再重开一次。

### 7.4 三项完成后的自动流程（Agent 执行，无需你操作）
1. `node scripts/sync-cloudfunction-deps.js` → 同步云函数自包含依赖。
2. `cli.bat cloud functions deploy generate --project <路径> -e <envId>` → 部署（FR-16 审批后）。
3. HTTP 网关 `POST /v1/functions/generate` 用 JWT 调用 → 验证云端返回 `gfig-ui/2.0` 9 卡。
4. `cli.bat upload` / `preview` → 上传内测包、生成预览二维码（仅内测，不提审不发布）。
5. 云端回归比对本地（复用 `verify_upload_e2e.py` U1/U2）→ 报告结果。

> 内测边界：全程**不提审、不发布、不配体验成员**；预览/真机调试二维码仅你自己扫码验证。

## 八、云工作对象清单（v1.2.0，CodeBuddy 插件交接）

> **定位**：本清单是**交接给小程序开发者工具内 CodeBuddy 插件**的执行对象（该通道已有上传/运行成功先例，本次为版本迭代）。WorkBuddy 侧已完成全部可自动工作并验证工作树干净（HEAD `a1f3668`）；本清单只列「上传什么／测什么／目标参数」，不重述方案。插件侧按本清单执行即可，无需 WorkBuddy 的桌面授权或服务端口。

### 8.1 固定参数（唯一真源＝磁盘，禁凭记忆改）
| 参数 | 值 | 来源 |
|---|---|---|
| 小程序 AppID | `wxf8cafcbd1b29d45e` | `miniprogram/project.config.json` |
| 云开发环境 ID | `prod-yourproject-d1edkf3f389a566` | 用户提供，业务网关实测可达 |
| 地域 | `ap-shanghai` | 用户给定 |
| 小程序工程根 | `D:/03_Softwares/Portable/fuzzy-input-grid/miniprogram` | 仓内 `miniprogram/` |
| 云函数上传私钥 | `D:/03_Softwares/Portable/private.wxf8cafcbd1b29d45e.key` | 用户提供（RSA PEM，1679 B） |
| 业务网关 JWT | `D:/03_Softwares/Portable/prod-yourproject-d.md` | 用户提供（aud＝envId，勿回显内容） |
| 边界 | 纯内测：**不提审、不发布、不配体验成员** | 用户裁定 |

### 8.2 上传对象（两类，均自包含）
| # | 对象 | 路径 | 说明 |
|---|---|---|---|
| U1 | 云函数 `generate` 整目录 | `miniprogram/cloudfunctions/generate/` | **已自包含**：`index.js` require 指向 `./vendor/`；vendor 含 provider/errors/provider-api＋manifest（由 `scripts/sync-cloudfunction-deps.js` 从真源同步）。上传前 MUST 跑 `node scripts/sync-cloudfunction-deps.js` 并过 `tests/verify_cloudfunction_bundle.py` |
| U2 | 小程序前端代码包 | `miniprogram/` 整目录（含 `app.*`／`pages/`／`tokens.*`／`cloudfunctions/`） | 版本迭代包；含输入页＋结果页＋九格导航＋视觉 token。由 CodeBuddy 插件走其既有上传通道上传 |

### 8.3 测试对象（本地闸＋云端回归）
| # | 对象 | 命令/入口 | 判据 |
|---|---|---|---|
| T1 | 全门禁（九道） | `python tests/precommit_gate.py --mode full` | `EXIT=0`，含云函数自包含闸（BUNDLE-FAIL=0） |
| T2 | 云函数自包含一致性 | `python tests/verify_cloudfunction_bundle.py` | vendor 与真源 sha256 一致；Node 直调返回 `gfig-ui/2.0` 9 卡 |
| T3 | 云端函数回归 | HTTP `POST https://{envId}.api.tcloudbasegateway.com/v1/functions/generate`，Bearer＝JWT，body `{"raw_input":"..."}` | 云端返回与本地同契约（`verify_upload_e2e.py` U1/U2 比对）；鉴权失败为 401 `INVALID_CREDENTIALS`，函数缺失为 404 `FUNCTIONS_NOT_FOUND`（部署未生效） |
| T4 | 数据库只读回归 | `POST /v1/database/instances/(default)/databases/(default)/commands` + `{"commands":[{"listCollections":1,"nameOnly":true}]}` | HTTP 200，集合 `sys_department`／`relation_data_depart`／`sys_user`（已实测基线） |
| T5 | 真机预览（人工确认项） | CodeBuddy 插件生成预览二维码 → 手机扫码 | 九卡可滑、复制逐字一致；不提审不发布 |

### 8.4 执行顺序（插件侧）
1. `node scripts/sync-cloudfunction-deps.js`（生成端同步，禁手工改 vendor）。
2. T1＋T2 本地闸全绿。
3. 上传 U1 云函数 `generate` 到 envId；失败按错误码定位（401＝凭据、404＝部署未生效）。
4. T3 云端函数回归通过。
5. 上传 U2 小程序前端包（版本迭代）；T5 预览二维码真机核对。
6. T4 数据库只读基线复核；报告结果。

### 8.5 审批与边界
- 上传属不可逆动作，按 `governance/approval-store.js` 的 FR-16 审批链（propose→approve→revalidate→commit）留痕；本清单是执行对象清单，**不替代审批**。
- 内测迭代沿用既有授权上下文；若插件侧要求二次确认，按其既有流程确认，不绕。
- 凭据（私钥/API Key/JWT）从文件读取，MUST NOT 回显内容或写入日志。

> 版本记录：v1.2.0（2026-11-19）新增第八章云工作对象清单，定位由「WorkBuddy 自执行」改为「CodeBuddy 插件交接执行」；v1.1.0 业务网关可达订正保留。
