---
title: 微信小程序 + CloudBase 后台 · AI 构建规范
id: fig-wechat-mp-cloudbase-ai-build-spec
type: spec
asset_class: doc
domain: engineering
status: superseded
level: v3.2
version: 3.2.0
language: zh-CN
owner: ben
updated_at: 2026-11-23
tags: [小程序, CloudBase, AI 构建规范, 门禁, 数据契约, 阶段门禁, 电商域]
---

# 微信小程序 + CloudBase 后台 · AI 构建规范 v3.2（合并版 · 一致性修订）

> **superseded 订正注（2026-11-23，ben 三项裁决：① 平台级托管 ② 纯度门禁入骨架 ③ 吸收合并）**：本件自 v4.0.0 起被解耦重构取代——电商域内容整体迁出至平台级技能 `~/.workbuddy/skills/mp-cloudbase-build-spec/references/instances/ecommerce.md`；通用本体升 v4.0（同技能 `references/spec-v4.md`，含 P-1 立项前置段、INST 实例化声明、C5 扫描域修复、实例槽位机制）；解耦纯度机检 `scripts/decoupling_purity_gate.py`。本件正文保留不回改（append-only），仅 status 转 superseded；新实例化与修订一律在平台级技能进行，MUST NOT 回改本件。

> **元数据摘要**：面向 AI 编码 Agent 的小程序 + CloudBase 后台构建规范。触发条件摘要：个人主体 AppID、微信开发者工具云开发、单环境、原生开发、不发布。五条触发条件 T1–T5 全真方激活；任一为假输出 trigger_mismatch 并终止。baseline v3.1.2；supersedes [v1.0, v1.1, v2.0]；effective_scope：单环境开发与体验版交付，不含审核、发布、生产部署。

## §0 元数据与使用约定

### 0.1 情态词体系

本规范全部规范性义务仅由四个词承载。其他任何表达义务的写法 MUST 改写为这四个词之一。

| **情态词**  | **语义**                   | **违反后果**        |
| -------- | ------------------------ | --------------- |
| MUST     | 强制要求，无条件执行               | 门禁判定 false，阻断下游 |
| MUST NOT | 强制禁止，无条件不执行              | 门禁判定 false，阻断下游 |
| SHOULD   | 推荐执行，偏离须在 gate\_log 记录理由 | 不阻断，须留痕         |
| MAY      | 可选执行，不影响判定               | 无               |

构词豁免：`可求值`、`可复现`、`可替换`、`可判定`、`可独立复现` 中的「可」为构词成分，不表示义务，不构成情态词。`必须`、`应当`、`需要`、`建议`、`禁止`、`不得` 等写法 MUST NOT 用于承载规范性义务；出现即视为规范缺陷，须改写。

### 0.2 编号体系

| **前缀** | **含义**  | **数量**        |
| ------ | ------- | ------------- |
| T      | 触发条件    | T1–T5         |
| I      | 前置输入    | I1–I11        |
| S      | 范围内条目   | S1–S5         |
| O      | 范围外条目   | O1–O8         |
| C      | 强制条款    | C1–C13        |
| R      | 硬约束     | R1–R14        |
| D      | 数据层约束   | D1–D4         |
| G      | 验收门禁    | G1–G20        |
| B      | 回退策略    | B1–B5         |
| E      | 异常判定    | E1–E13        |
| K      | 冲突与口径登记 | K1–K6         |
| X      | 边界外不纳入项 | X1–X4         |
| SRC    | 来源登记    | SRC-01–SRC-11 |

### 0.3 执行顺序声明

执行顺序 MUST 为 §0→§1→§2→§3→§4→§5→§6→§7→§8→§9→§10→§11→§12→§13→§14→§15→§16。MUST NOT 跳节。任一节判定失败，MUST 停止并输出失败节编号与失败条目编号。

### 0.4 条款可求值要求

每条约束 MUST 具备四要素：条件、动作、证据、判定。缺任一要素的条款 MUST NOT 执行，MUST 登记为 blocker\_register 条目。

## §1 术语约定

| **术语**            | **定义**                                                        | **禁用写法**       |
| ----------------- | ------------------------------------------------------------- | -------------- |
| 原生开发              | 使用微信小程序原生框架（WXML/WXSS/JS/JSON）构建，不引入跨端框架                      | 混称「小程序框架」      |
| AI 编码 Agent       | 执行本规范的自动化编码主体，含客户端与 CLI 两种形态                                  | 「AI 助手」「智能体」   |
| 该单人               | 本规范的唯一人类执行者与复核者                                               | 「团队」「我们」       |
| 原型工程              | 由原型工具产出的高保真单端设计工程                                             | 「设计稿」「UI 图」    |
| 小程序工程根目录          | 含 app.js、app.json、app.wxss、project.config.json 的目录            | 「项目根」          |
| TabBar            | 小程序原生底部导航栏，由 app.json 的 tabBar 字段声明                           | 「底部菜单」「导航条」    |
| Computer-Use      | AI Agent 通过图形界面操作浏览器或工具的能力                                    | 「RPA」          |
| CloudBase         | 腾讯云开发平台，提供数据库、云函数、存储能力                                        | 「云开发平台」泛称      |
| CloudBase MCP     | 供 AI Agent 调用 CloudBase 能力的协议服务端                              | 「云开发插件」        |
| CloudBase SITE    | CloudBase 静态托管能力，本规范范围外                                       | 「静态网站」         |
| 云环境标识             | env\_id，单环境唯一标识，全文仅一处定义                                       | 「环境 ID」「env」混用 |
| 体验版               | 未提交审核、仅供真机预览的版本                                               | 「测试版」「内测版」     |
| 封版交付              | P8 阶段完成的本地归档交付状态                                              | 「上线」「发布」       |
| gate\_log         | 门禁执行日志，逐条记录判定式与结果                                             | 「检查记录」         |
| blocker\_register | 阻断项登记表，记录未决项与挂账原因                                             | 「问题清单」         |
| release\_boundary | 交付边界声明文件，含 submitted/published/restricted\_category\_used 三字段 | 「发布说明」         |
| 金额单位              | 整数分（integer，单位：分）                                             | 「元」「浮点金额」      |
| 量化边界              | 平台与工程的可求值上限集合                                                 | 「性能指标」         |
| 后台管理              | 基于 CloudBase 的运营侧管理界面，本地运行                                    | 「CMS」「中台」      |
| 数据契约              | 集合、字段、索引、读写方的固定约定                                             | 「数据模型」泛称       |
| 证据                | 可独立复现的产物，按 evidence/P\{n}/ 归档                                 | 「截图」「记录」       |

## §2 触发条件 T1–T5

五条触发条件 MUST 全真方可激活本规范。任一为假，MUST 输出 `trigger_mismatch` 并终止，MUST NOT 降级执行、MUST NOT 部分执行、MUST NOT 以「近似满足」替代。

| **编号** | **触发条件**                      | **判定式**                                                       | **为假时动作**                   |
| ------ | ----------------------------- | ------------------------------------------------------------- | --------------------------- |
| T1     | 交付目标为微信小程序原生工程 + CloudBase 后台 | 工程根目录存在 app.json 且 project.config.json 的 cloudfunctionRoot 非空 | 输出 `trigger_mismatch:T1`，终止 |
| T2     | 主体为个人主体 AppID，且仅用于开发预览与体验版    | AppID 主体类型 = 个人，且交付目标不含审核与发布                                  | 输出 `trigger_mismatch:T2`，终止 |
| T3     | 使用微信开发者工具且已开通云开发              | 开发者工具版本支持云开发面板，云开发已开通并存在 env\_id                              | 输出 `trigger_mismatch:T3`，终止 |
| T4     | 采用原生开发，不引入跨端框架                | 工程内无 uni-app / Taro 依赖与构建配置                                   | 输出 `trigger_mismatch:T4`，终止 |
| T5     | 交付止于体验版，不提交审核、不发布、不启用受限类目     | release\_boundary 三字段均可置 false                                | 输出 `trigger_mismatch:T5`，终止 |

判定证据 MUST 写入 `evidence/P0/trigger_check.md`，逐条记录 T1–T5 的判定式、实测值与结论。五条结论全为 true 时，MUST 在 gate\_log 写入 `trigger_pass:true` 后方可进入 §3。

## §3 前置输入 I1–I11

I1–I11 MUST 在 P0 阶段逐条核验。任一未就绪，MUST 执行对应缺失动作，MUST NOT 进入 P1。核验结果 MUST 写入 `evidence/P0/input_readiness.md`。

| **编号** | **输入**             | **就绪判据**                              | **缺失动作**                                    |
| ------ | ------------------ | ------------------------------------- | ------------------------------------------- |
| I1     | PRD 冻结             | PRD 含页面清单、核心功能清单、后台管理域清单三项，且状态为冻结     | 停止，要求补齐三项后重新冻结；MUST NOT 以口头描述替代             |
| I2     | 个人主体 AppID         | AppID 主体类型为个人，用途限定为开发预览与体验版           | 停止，登记 blocker\_register；MUST NOT 借用他人 AppID |
| I3     | 微信开发者工具            | 版本支持云开发面板，云开发已开通                      | 升级工具或开通云开发后重核                               |
| I4     | Node.js            | 版本为当前 LTS                             | 安装当前 LTS 后重核；MUST NOT 使用非 LTS 版本            |
| I5     | AI 编码客户端 + CLI     | 二者择一，且仅配置一套                           | 停用多余一套，避免双写冲突                               |
| I6     | 原型工具               | 响应式外观已关闭、单端高保真、工程存于本地                 | 关闭响应式外观并重存本地后重核                             |
| I7     | 技能包                | 含 HTML→小程序转换技能与 TabBar 图标生成技能         | 补齐两项技能后重核                                   |
| I8     | agent.md           | 字数 ≤2000 字，含执行约束摘要                    | 裁剪至 2000 字以内后重核                             |
| I9     | CloudBase MCP / 技能 | 含数据库读写能力与 OAuth 授权能力                  | 补齐能力后重核；缺 OAuth 则 P7 不可执行                   |
| I10    | 云环境标识              | env\_id 全文仅一处定义，prod 标注 `not_created` | 收敛为单处定义后重核                                  |
| I11    | AppSecret          | 仅存于环境变量，不落代码、不落产物                     | 移入环境变量并清理历史痕迹后重核                            |

## §4 范围

### 4.1 范围内 S1–S5

| **编号** | **范围内条目**                  | **交付物**                           |
| ------ | -------------------------- | --------------------------------- |
| S1     | 小程序原生前端工程（页面、TabBar、样式、交互） | 小程序工程根目录                          |
| S2     | CloudBase 单环境数据库与云函数       | 集合、索引、cloudfunctions/             |
| S3     | 数据契约与接口契约                  | 契约文档 + 实现一致性证据                    |
| S4     | 后台管理界面（本地运行）               | 后台工程 + 本地启动脚本                     |
| S5     | 封版交付与证据归档                  | release\_boundary + evidence/ 目录树 |

### 4.2 范围外 O1–O8

O1–O8 为穷举清单。MUST NOT 追加未列项，MUST NOT 静默省略任一项。每项 MUST 在 `evidence/P0/scope_declaration.md` 中显式声明为 out\_of\_scope。

| **编号** | **范围外条目**                  |
| ------ | -------------------------- |
| O1     | 微信支付、虚拟支付                  |
| O2     | 订阅消息、消息推送                  |
| O3     | 多端构建（App / H5 / 支付宝 / 抖音）  |
| O4     | 跨端框架（uni-app / Taro）工程细节   |
| O5     | 提交审核与发布                    |
| O6     | 需企业或个体工商户资质的类目             |
| O7     | 对外公网服务、静态托管、自定义域名、对外 HTTPS |
| O8     | 生产环境创建与部署                  |

### 4.3 越界请求响应表

| **越界请求**          | **命中条目** | **响应动作**                                                       |
| ----------------- | -------- | -------------------------------------------------------------- |
| 接入支付或订阅消息         | O1 / O2  | 拒绝执行，输出 `scope_exit:O1` 或 `scope_exit:O2`，登记 blocker\_register |
| 要求多端构建或跨端框架       | O3 / O4  | 记录判定结论，输出 `scope_exit:O3`，终止                                   |
| 要求提交审核、发布或启用受限类目  | O5 / O6  | 拒绝执行，输出 `scope_exit:O5`，终止                                     |
| 要求公网访问、自定义域名或生产部署 | O7 / O8  | 拒绝执行，输出 `scope_exit:O7`，终止                                     |

越界请求 MUST NOT 以「先做后补」方式处理。MUST NOT 在阶段内自行裁剪或扩展范围；确需变更，MUST 另立变更申请。

## §5 强制条款 C1–C13

C1–C13 为全局强制条款，优先级高于阶段内动作。任一违反，MUST 停止当前阶段并回退至本阶段 entry。

| **编号** | **条款**                                                                                                          | **检查式**                               |
| ------ | --------------------------------------------------------------------------------------------------------------- | ------------------------------------- |
| C1     | 唯一执行入口：全部构建动作 MUST 由 AI 编码 Agent 经本规范驱动，该单人仅执行复核与授权                                                             | 检查 gate\_log 是否逐阶段记录执行主体；缺失即 false    |
| C2     | 阶段串行：P0→P8 MUST 顺序执行，MUST NOT 并行、MUST NOT 跳阶段                                                                   | 检查 evidence/ 下 P\{n} 目录是否连续无缺号        |
| C3     | 功能链路不裁剪：购物车、订单闭环、后台管理三条链路 MUST 全部实现，MUST NOT 以裁剪处理                                                              | 检查对象清单与 PRD 差集是否为 ∅；购物车模块是否存在         |
| C4     | 不发布：MUST NOT 提交审核、MUST NOT 发布、MUST NOT 宣称上线                                                                     | 检查 release\_boundary 三字段是否均为 false    |
| C5     | 主体资格口径：个人主体 MAY 提交审核并发布非受限类目版本；含购物车或订单按钮、立即购买流程的电商模式属个人主体未开放类目，代码审核将因类目不符驳回；本规范不发布属范围选择，MUST NOT 表述为主体资格不足或资格受限 | 检查全文是否出现「资格不足」「资格受限」表述；出现即 false      |
| C6     | 单环境：MUST 仅使用一个 env\_id，prod 标注 `not_created`；跨环境操作 MUST 显式指定                                                    | 检查 env\_id 定义处数 = 1                   |
| C7     | 不接支付与推送：MUST NOT 引入支付 SDK、MUST NOT 调用订阅消息接口                                                                     | 检查依赖清单与接口调用清单命中数 = 0                  |
| C8     | 四文件：agent.md、数据契约、接口契约、release\_boundary MUST 置于根目录且版本受控                                                        | 检查四文件路径与版本记录                          |
| C9     | 检查式要求：每条约束 MUST 具备条件、动作、证据、判定四要素                                                                                | 检查条款表是否含检查式列                          |
| C10    | 来源要求：事实性陈述 MUST 带 SRC 编号；无来源数值 MUST NOT 写入                                                                      | 检查数值出现处是否均有 SRC 引用                    |
| C11    | 数据契约固定：集合与字段 MUST 按 §7 执行，MUST NOT 临时增删                                                                         | 检查实际集合与 §7.1 清单差集是否为 ∅                |
| C12    | 自包含：文件 MUST 自包含，MUST NOT 跨文档引用                                                                                  | 检查是否出现「合读」「沿用旧版」「见上文文档」               |
| C13    | 门禁强度不降级：MUST NOT 以降级交付（B3）绕过任一 G 项判定                                                                            | 检查 gate\_log 是否存在 bypass 记录；存在即 false |

## §6 技术选型判定

### 6.1 六序值判定表

选型 MUST 按序值 1→6 依次判定，命中即停。命中序值 2 或 3 时，MUST 记录判定结论并输出 `scope_exit:O3` 终止，MUST NOT 在本规范内实施多端构建。

| **序值** | **判定条件**                       | **结论**     | **后续动作**                   |
| ------ | ------------------------------ | ---------- | -------------------------- |
| 1      | 原生小程序 + CloudBase，单环境，个人主体，不发布 | 命中本规范      | 进入 §7                      |
| 2      | 需同时输出 App / H5 / 支付宝 / 抖音多端    | 命中 O3      | 记录结论，输出 `scope_exit:O3`，终止 |
| 3      | 需采用 uni-app / Taro 跨端框架        | 命中 O3 / O4 | 记录结论，输出 `scope_exit:O3`，终止 |
| 4      | 需接入支付或订阅消息                     | 命中 O1 / O2 | 输出 `scope_exit:O1`，终止      |
| 5      | 需提交审核、发布或启用受限类目                | 命中 O5 / O6 | 输出 `scope_exit:O5`，终止      |
| 6      | 需公网服务、自定义域名或生产部署               | 命中 O7 / O8 | 输出 `scope_exit:O7`，终止      |

### 6.2 五要素刚性要求与禁用断言

选型结论 MUST 同时满足五要素：框架为原生、后端为 CloudBase、环境为单环境、主体为个人、交付止于体验版。任一要素不满足，MUST 回到 6.1 重新判定。

禁用断言：MUST NOT 断言「已上线」「已发布」「交易闭环已完成」「支持多端」「生产可用」。上述断言与 C4、C5、R7 冲突，出现即判定门禁 false。

## §7 数据契约

### 7.1 十张表固定清单

集合名 MUST 与下表完全一致，MUST NOT 改名、MUST NOT 增删。九张业务对象表参与 PRD 功能映射；admin\_users 承载后台口令，不参与 PRD 功能映射。

| **集合**              | **职责**  | **关键字段**                                                  | **索引要求**                  | **读写方**   |
| ------------------- | ------- | --------------------------------------------------------- | ------------------------- | --------- |
| categories          | 商品分类    | name、sort、status                                          | status+sort 复合索引          | 小程序读、后台读写 |
| products            | 商品      | name、category\_id、price、stock、images、status               | category\_id+status 复合索引  | 小程序读、后台读写 |
| banners             | 首页轮播    | image、link\_type、link\_id、sort、status                     | status+sort 复合索引          | 小程序读、后台读写 |
| seckill\_activities | 秒杀活动    | title、start\_at、end\_at、status                            | status+start\_at 复合索引     | 小程序读、后台读写 |
| seckill\_items      | 秒杀明细    | activity\_id、product\_id、seckill\_price、limit\_per\_user  | activity\_id 单字段索引        | 小程序读、后台读写 |
| cart                | 购物车     | openid、product\_id、quantity、checked                       | openid+product\_id 复合唯一索引 | 小程序读写     |
| orders              | 订单      | openid、items（快照内嵌）、total\_amount、status、address\_snapshot | openid+created\_at 复合索引   | 小程序读写、后台读 |
| addresses           | 收货地址    | openid、name、phone、region、detail、is\_default               | openid 单字段索引              | 小程序读写     |
| users               | 小程序用户资料 | openid、nickname、avatar、last\_login\_at                    | openid 唯一索引               | 小程序读写、后台读 |
| admin\_users        | 后台管理账号  | login\_id、password\_hash、salt、must\_reset、role、status     | login\_id 唯一索引            | 后台读写      |

admin\_users 单列理由：R5 与 G7 的判定对象为后台口令，MUST 有独立承载表。该表字段 MUST 含登录标识、口令哈希与盐、首登重置标记、角色、状态五项，缺一即判定 false。

### 7.2 字段级规则

* **金额字段 MUST 统一命名为 `monetary_amount`，类型 integer，单位分。MUST NOT 使用浮点、MUST NOT 使用字符串**。
* **订单明细 MUST 以快照内嵌于 orders 的 `items` 字段**，MUST NOT **另建明细表**。
* 购物车 MUST 使用 cart 单表，MUST NOT 按用户分表。
* 口令 MUST 仅存加盐哈希与盐，MUST NOT 存明文、MUST NOT 落日志、MUST NOT 入产物。
* 手机号 MUST 在日志中脱敏，保留前 3 位与后 4 位。
* 引用字段 MUST 存被引用记录的 `_id`，MUST NOT 存业务名称。
* 所有表 MUST 含 `created_at` 与 `updated_at` 两个时间字段。

### 7.3 输入输出契约与错误语义

云函数响应 MUST 统一为 `{code, message, data}`。`code` 为整数，0 表示成功，非 0 表示失败。`data` MUST NOT 为 undefined，无数据时 MUST 返回 null 或空数组。

```json
{ "code": 0, "message": "ok", "data": { "list": [], "total": 0 } }
```

* 单次返回 MUST ≤16MB。超限 MUST 分页或裁剪字段，MUST NOT 截断 JSON 造成非法结构。
* 入参 MUST 校验必填项与类型，校验失败 MUST 返回非 0 code 与可定位的 message。
* 云函数 MUST 从环境变量读取 env\_id，MUST NOT 从入参接收 env\_id。

### 7.4 数据层约束 D1–D4

| **编号** | **约束**                                        | **检查式**                    |
| ------ | --------------------------------------------- | -------------------------- |
| D1     | 金额 MUST 为整数分，MUST NOT 使用浮点                    | 扫描金额字段类型，非 integer 命中数 = 0 |
| D2     | 登录授权、秒杀、地址、订单四项 MUST 在数据设计评审前纳入，MUST NOT 事后补写 | 检查评审记录时间戳早于实现时间戳           |
| D3     | 出包 ≤16MB、索引 ≤20、集合数按套餐配额                      | 三项实测值均不超限                  |
| D4     | 配额存在套餐口径差异，下单前 MUST 以控制台实际套餐页为准               | 检查是否留存套餐页截图证据              |

### 7.5 量化边界表

| **项目**      | **上限** | **来源** |
| ----------- | ------ | ------ |
| 单次云函数返回体积   | 16MB   | SRC-02 |
| 单文档体积       | 16MB   | SRC-02 |
| 单集合索引数      | 20     | SRC-03 |
| 小程序出包体积     | 16MB   | SRC-04 |
| 云函数内存       | 256MB  | SRC-05 |
| agent.md 字数 | 2000 字 | 本规范约定  |
| 集合数         | 按套餐配额  | SRC-06 |

## §8 阶段门禁 P0–P8

每阶段 MUST 含 entry、actions、artifacts、exit、failure 五元组。失败 MUST 回退本阶段，MUST NOT 向下游传递未定项。

### P0 规范层

* **entry**：I1–I11 已核验；T1–T5 全真。
* **actions**：① 写入 trigger\_check.md；② 写入 input\_readiness.md；③ 写入 scope\_declaration.md，O1–O8 逐条声明；④ 固化 agent.md（≤2000 字）；⑤ 建立 evidence/ 目录树。
* **artifacts**：`evidence/P0/trigger_check.md`、`input_readiness.md`、`scope_declaration.md`、根目录 `agent.md`。
* **exit**：T1–T5 全 true；I1–I11 全就绪；O1–O8 全声明；agent.md 字数 ≤2000。
* **failure**：任一不满足，回退 P0，登记 blocker\_register，MUST NOT 进入 P1。

### P1 原型

* **entry**：P0 exit 全 true。
* **actions**：① 关闭原型工具响应式外观；② 设定 iOS 单端高保真；③ 确认所用模型具备 image\_input 能力；④ 按 PRD 页面清单逐页建模；⑤ 以标记框选方式提交修订；⑥ 导出 ZIP，MUST 保留 `screens/` 与 `assets/common.css`。
* **artifacts**：原型 ZIP、`evidence/P1/screens_manifest.md`、修订记录。
* **exit**：响应式外观为关闭；单端为 iOS；模型 image\_input 能力已确认；ZIP 内含 screens/ 与 assets/common.css；页面数与 PRD 页面清单差集 = ∅。
* **failure**：模型无 image\_input 能力，MUST 更换模型后重做 P1，MUST NOT 以文字描述替代视觉输入。

### P2 转换

* **entry**：P1 exit 全 true。
* **actions**：① `screens/` 目录映射为 `pages/`；② `assets/common.css` 转换为 WXSS；③ 配置原生 TabBar；④ 生成 selected / unselected 二态图标；⑤ 图片渲染成文字的节点 MUST 走 iconfont 替换；⑥ 样式拥挤或错位的页面 MUST 移交 P3，MUST NOT 在 P2 内强行修复。
* **artifacts**：小程序工程根目录、`evidence/P2/convert_log.md`、二态图标资源。
* **exit**：pages 数与 screens 数一致；TabBar 为原生且每 tab 具备二态资源；iconfont 替换清单完整；移交 P3 的页面清单已落盘。
* **failure**：转码后图片显示为文字且未替换，回退 P2 重做替换。

### P3 视觉收敛

* **entry**：P2 exit 全 true。
* **actions**：① 先落盘 `defect_list`，逐条记录位置与类型，类型限定为溢出、错位、尺寸异常、滚动失效四类；② 逐页截图比对并修复；③ 上下文压缩前 MUST 确认 defect\_list 已落盘；④ 残留缺陷 MUST 二次补修；⑤ 统计四类计数：溢出、按钮错位、尺寸异常、区域不滚动。
* **artifacts**：`evidence/P3/defect_list.md`、逐页截图、修复前后对照。
* **exit**：溢出计数 = 0；按钮错位计数 = 0；尺寸异常计数 = 0；区域不滚动计数 = 0；defect\_list 已落盘且状态全为 closed。
* **failure**：上下文压缩导致 defect\_list 丢失，回退 P3 重建清单，MUST NOT 凭记忆补写。

### P4 数据契约

* **entry**：P3 exit 全 true。
* **actions**：① env\_id 写入 app.js 的 `wx.cloud.init`，全文仅一处；② 一次性定义全部业务对象，MUST NOT 分批追加；③ 契约评审执行「需求项 ⊆ 数据设计项」判定；④ 登录授权、秒杀、地址、订单四项必检。
* **artifacts**：数据契约文档、`evidence/P4/contract_review.md`。
* **exit**：env\_id 定义处数 = 1；需求项与数据设计项差集 = ∅；四项必检全通过。
* **failure**：四项缺失任一项，回退 P4 补写，MUST NOT 进入 P5。

### P5 接口实现

* **entry**：P4 exit 全 true。
* **actions**：① 按契约建集合与索引；② 云函数部署至 `cloudfunctions/`；③ 云端测试初始化数据；④ 校验返回码、写入条数与幂等性；⑤ 报错 MUST 归因，MUST NOT 以重试掩盖；⑥ 部署连续 2 次失败 MUST 进入回退策略。
* **artifacts**：`cloudfunctions/`、`evidence/P5/deploy_log.md`、云端测试记录。
* **exit**：集合与索引与契约一致；返回码全为 0；写入条数与预期一致；幂等复测通过。
* **failure**：部署连续 2 次失败，执行 B1 阶段级回退。

### P6 业务闭环

* **entry**：P5 exit 全 true。
* **actions**：① 登录授权页与 openid 关联；② 地址录入与选择 MUST 为真实页面且具备写入能力，MUST NOT 以提示替代；③ 联调加购→地址→创建订单→orders 持久化；④ 状态机止于「待支付」。
* **artifacts**：`evidence/P6/flow_test.md`、orders 持久化截图。
* **exit**：openid 关联成功；地址写入成功；orders 存在持久化记录；订单状态为「待支付」。
* **failure**：地址页以提示替代，回退 P6 重建真实页面。

### P7 后台管理

* **entry**：P6 exit 全 true；I9 含 OAuth 能力。
* **actions**：① 先读表结构再生成模块；② 模块清单 MUST 为仪表盘、分类、商品、首页配置、秒杀、订单、用户与地址、购物车八项，购物车 MUST 实现，MUST NOT 以裁剪处理；③ 强制登录鉴权；④ OAuth 授权获取密钥；⑤ 默认口令首登强制重置，口令加盐哈希；⑥ 浏览器自动化逐模块验证，并由该单人复核；⑦ 重点修复「编辑提示成功但数据未变」与「图片无法上传」。
* **artifacts**：后台工程、`evidence/P7/module_check.md`、复核签字记录。
* **exit**：八模块全可运行；鉴权生效；首登重置生效；两类重点缺陷计数 = 0；该单人复核通过。
* **failure**：编辑提示成功但数据未变，回退 P7 修复写入链路；图片无法上传，回退 P7 修复存储链路。

### P8 封版交付

* **entry**：G1–G12 全 true；G13、G14 于本阶段 actions ④ 完成后判定，判定前 MUST NOT 宣称封版。
* **actions**：① 后台本地归档与启动；② MUST NOT 上传静态托管、MUST NOT 取公网域名、MUST NOT 绑定自定义域名；③ 小程序体验版真机预览；④ 产出 release\_boundary，字段 `submitted=false`、`published=false`、`restricted_category_used=false`；⑤ 终止流水线；⑥ prod 保持 `not_created`。
* **artifacts**：`release_boundary.json`、`evidence/P8/`、本地启动脚本。
* **exit**：三字段全 false；体验版真机预览成功；无公网域名、无自定义域名、无对外 HTTPS；prod 为 `not_created`。
* **failure**：任一字段为 true，回退 P8 并登记 blocker\_register，MUST NOT 宣称交付完成。

## §9 硬约束 R1–R14

R1–R14 为不可协商约束。任一判定 false，MUST 阻断 P8 交付出口。

| **编号** | **约束**                                                                                                                                                           | **检查方式**                                | **来源**        |
| ------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------- | ------------- |
| R1     | 密钥、AppID、AppSecret MUST 经环境变量注入                                                                                                                                  | 全仓扫描密钥字面量，命中数 = 0                       | SRC-07        |
| R2     | MUST 单环境且标注；跨环境 MUST 显式指定                                                                                                                                        | env\_id 定义处数 = 1；prod 标注 `not_created`  | SRC-01        |
| R3     | 云函数内存 256MB；单次返回 ≤16MB                                                                                                                                           | 控制台配置截图 + 返回体积实测                        | SRC-05、SRC-02 |
| R4     | 单集合索引 ≤20                                                                                                                                                        | 逐集合索引计数                                 | SRC-03        |
| R5     | 后台口令首登重置并加盐哈希；明文 MUST NOT 落库、落日志、入产物                                                                                                                             | 扫描 admin\_users 字段类型；扫描日志与产物明文命中数 = 0   | SRC-07        |
| R6     | 前端 MUST NOT 含商户号、签名密钥、金额计算                                                                                                                                       | 前端产物扫描三类命中数 = 0                         | SRC-09        |
| R7     | 订单状态机止于「待支付」，MUST NOT 宣称交易闭环                                                                                                                                     | 检查状态枚举与文案断言                             | SRC-09        |
| R8     | MUST 使用原生 TabBar，每 tab 具备二态资源                                                                                                                                    | 检查 app.json tabBar 字段与图标文件数             | SRC-04        |
| R9     | 对象清单与 PRD 一一对应，差集 = ∅                                                                                                                                            | 双向差集计算                                  | SRC-01        |
| R10    | 截图 MUST NOT 作为唯一验收，MUST 有可复现测试                                                                                                                                   | 检查是否存在可执行测试脚本                           | SRC-08        |
| R11    | 日志 MUST 脱敏                                                                                                                                                       | 扫描手机号、openid 明文命中数 = 0                  | SRC-07        |
| R12    | 四份文件（agent.md、数据契约、接口契约、release\_boundary）MUST 置于根目录且版本受控，清单见 §5 C8                                                                                              | 检查路径与版本记录                               | 本规范约定         |
| R13    | MUST NOT 提交审核、MUST NOT 发布、MUST NOT 启用受限类目、MUST NOT 宣称上线；MP 后台审核中与已发布版本数 = 0                                                                                      | 检查 MP 后台版本列表计数                          | SRC-08、SRC-10 |
| R14    | MUST NOT 跨文档引用，文件 MUST 自包含。扫描域 = §5–§11 规范性正文（C1–C13、R1–R14、G1–G20、E1–E13、B1–B5）；排除清单：§0 历史标识、§4.3 越界请求响应表、§6.2 禁用断言示例、§13 来源登记、§14 边界外不纳入项、§15 修订记录的版本引述、本行检测词表 | 扫描域内「合读」「沿用旧版」「见上文文档」「见旧版」「另见附件」命中数 = 0 | 本规范约定         |

## §10 验收门禁 G1–G20

每项 MUST 含判定式、evidence\_path、关联编号。evidence\_path MUST 非空。门禁结果值域限定为 admit／reject／exclude／terminate 四值；gate\_result 与 request\_result MUST 分列记录，MUST NOT 在同一行或同一格给出两个判定值；MUST NOT 以 request\_result = reject（请求被拒）作为门禁通过的依据。G1–G12 全 true 方可进入 P8；G13、G14 于 P8 actions ④ 完成后判定。全项 true 方可从 P8 交付出口放行。

| **编号** | **判定式**                                                                              | **evidence\_path**                   | **关联**     |
| ------ | ------------------------------------------------------------------------------------ | ------------------------------------ | ---------- |
| G1     | T1–T5 全 true                                                                         | evidence/P0/trigger\_check.md        | T1–T5      |
| G2     | I1–I11 全就绪                                                                           | evidence/P0/input\_readiness.md      | I1–I11     |
| G3     | O1–O8 全声明为 out\_of\_scope                                                            | evidence/P0/scope\_declaration.md    | O1–O8      |
| G4     | 原型 ZIP 含 screens/ 与 assets/common.css，页面差集 = ∅                                       | evidence/P1/screens\_manifest.md     | P1         |
| G5     | pages 与 screens 数一致，iconfont 替换清单完整                                                  | evidence/P2/convert\_log.md          | P2         |
| G6     | 溢出、按钮错位、尺寸异常、区域不滚动四类计数 = 0                                                           | evidence/P3/defect\_list.md          | P3         |
| G7     | 需求项与数据设计项双向差集 = ∅（admin\_users 除外）；登录授权／秒杀／地址／订单四项均在评审记录中；admin\_users 五字段齐备；口令为加盐哈希 | evidence/P4/contract\_review\.md     | R5、R9、D2   |
| G8     | 集合与索引与契约一致；返回码全 0；幂等复测通过                                                             | evidence/P5/deploy\_log.md           | R4、D3      |
| G9     | 原生 TabBar 且每 tab 具备二态资源                                                              | evidence/P2/tabbar\_check.md         | R8、P2      |
| G10    | 加购→地址→创建订单→orders 持久化全通；状态止于「待支付」                                                    | evidence/P6/flow\_test.md            | R7         |
| G11    | 后台本地可运行；体验版可预览；无公网域名、无自定义域名、无对外 HTTPS                                                | evidence/P8/boundary\_check.md       | O7、R13     |
| G12    | 八模块全可运行；该单人复核通过；两类重点缺陷计数 = 0                                                         | evidence/P7/module\_check.md         | C3、P7      |
| G13    | release\_boundary 三字段全 false；MP 后台审核中与已发布版本数 = 0                                     | evidence/P8/release\_boundary.json   | R13、SRC-10 |
| G14    | R14 扫描域内跨文档引用命中数 = 0（扫描域与排除清单见 §9 R14）                                               | evidence/P8/self\_contained\_scan.md | R14        |
| G15    | 源码与仓库历史无密钥、AppID、AppSecret 明文，命中数 = 0                                                | evidence/P8/secret\_scan.md          | R1         |
| G16    | 云函数内存 256MB；单次返回 ≤16MB，超限计数 = 0                                                      | evidence/P5/resource\_check.md       | R3         |
| G17    | 前端产物无商户号、签名密钥、金额计算逻辑，命中数 = 0                                                         | evidence/P5/frontend\_scan.md        | R6         |
| G18    | 存在可执行测试脚本，Computer-Use 截图非唯一验收                                                       | evidence/P6/test\_manifest.md        | R10        |
| G19    | 日志无口令、令牌、支付凭证、完整手机号，命中数 = 0                                                          | evidence/P7/log\_scan.md             | R11        |
| G20    | 四份文件在根目录且版本受控，缺项数 = 0                                                                | evidence/P8/file\_version\_check.md  | R12        |

门禁执行结果 MUST 逐条写入 `evidence/gate_log.md`，字段、取值域与行格式见 §16.5.1；任一 result 为 false，MUST 停止并回退至对应阶段。全项 true 方可从 P8 交付出口放行。

## §11 异常与回退

### 11.1 异常判定表

| **编号** | **条件**                  | **动作**                                    | **回退目标** |
| ------ | ----------------------- | ----------------------------------------- | -------- |
| E1     | 模型无 image\_input 能力     | 更换具备该能力的模型                                | P1       |
| E2     | 上下文压缩导致 defect\_list 丢失 | 重建清单，禁止凭记忆补写                              | P3       |
| E3     | 云端测试报错但数据已写入            | 先核对写入条数，再归因报错，禁止重复写入                      | P5       |
| E4     | 云函数部署失败                 | 连续 2 次失败即执行 B1                            | P5       |
| E5     | 单次返回 >16MB              | 分页或裁剪字段后重测                                | P5       |
| E6     | 索引 >20                  | 合并或删除低价值索引后重测                             | P5       |
| E7     | 原型转码后图片显示为文字            | 走 iconfont 替换                             | P2       |
| E8     | 原型缺登录或秒杀页面              | 补建页面后重导 ZIP                               | P1       |
| E9     | 后台编辑提示成功但数据未变           | 修复写入链路并复测                                 | P7       |
| E10    | 后台图片无法上传                | 修复存储链路并复测                                 | P7       |
| E11    | 后台登录异常                  | 核对 admin\_users 哈希与盐、鉴权中间件                | P7       |
| E12    | 请求支付或订阅消息               | 拒绝执行，输出 `scope_exit:O1` 或 `scope_exit:O2` | 终止       |
| E13    | 请求提交审核、发布或受限类目          | 拒绝执行，输出 `scope_exit:O5`                   | 终止       |

### 11.2 回退策略 B1–B5

* **B1 阶段级回退：回退至失败阶段 entry，重跑该阶段全部 actions，MUST NOT 只补失败单点**。
* **B2 产物回滚：回滚至上一稳定产物，含数据库快照；回滚后 MUST 校验集合与索引一致性**。
* **B3 降级交付：仅在非核心链路失败时启用，MUST 在 blocker\_register 登记降级项与影响面**，MUST NOT **降级 C3 所列三条链路**。
* **B4 选型证伪**：选型结论被证伪时，MUST 回到 §6.1 重新判定，MUST NOT 在阶段内自行改选。
* **B5 终止挂账**：无法在范围内解决时，MUST 终止并挂账，MUST NOT 转交他人、MUST NOT 硬推；同一阶段回退次数 ≥ 3 即 MUST 终止挂账，MUST 在 blocker\_register 记录挂账原因、已产出证据、未完成项与恢复条件。

## §12 冲突与口径登记

冲突项 MUST 并列保留，MUST NOT 单方删除。执行时 MUST 以本表口径为准。

| **编号** | **冲突项**               | **口径**                                                                                             |
| ------ | --------------------- | -------------------------------------------------------------------------------------------------- |
| K1     | 主体资格                  | 个人主体 MAY 提交审核并发布非受限类目版本；含购物车或订单按钮、立即购买流程的电商模式属个人未开放类目，审核将因类目不符驳回；本规范不发布属范围选择，MUST NOT 表述为资格不足或资格受限 |
| K2     | 返回体积 16MB / 6MB       | 以 16MB 为工程上限；6MB 为特定调用形态口径，不改变本规范判定                                                                |
| K3     | 内存 256MB / 128–2048MB | 以 256MB 为默认配置；可调区间不改变 R3 判定基线                                                                      |
| K4     | 函数数 50 / 150          | 以套餐实际配额为准，MUST 留存套餐页证据                                                                             |
| K5     | 审核时长                  | 本规范不涉及审核，MUST NOT 引用审核时长作为排期依据                                                                     |
| K6     | 配额套餐口径（见 §7.4 D4）     | 存在套餐差异，下单前 MUST 以控制台实际套餐页为准                                                                        |

## §13 来源登记 SRC-01–SRC-11

| **编号** | **来源**                 | **支撑事实**                             |
| ------ | ---------------------- | ------------------------------------ |
| SRC-01 | 微信小程序官方文档              | 原生框架与 app.json 配置规范；单环境 env\_id 定义方式 |
| SRC-02 | CloudBase 官方文档         | 云函数单次返回与单文档体积上限 16MB                 |
| SRC-03 | CloudBase 数据库文档        | 单集合索引数上限 20                          |
| SRC-04 | 微信小程序官方文档              | 主包与分包出包体积上限 16MB；原生 TabBar 配置方式      |
| SRC-05 | CloudBase 云函数文档        | 默认内存配置 256MB                         |
| SRC-06 | CloudBase 计费文档         | 集合数按套餐配额，存在套餐口径差异                    |
| SRC-07 | 微信开放平台与 CloudBase 安全文档 | AppSecret 须服务端保管；口令须加盐哈希存储           |
| SRC-08 | 微信小程序主体与版本管理文档         | 个人主体可正常提审并发布非受限类目版本                  |
| SRC-09 | 微信小程序类目开放文档            | 含购物车或订单按钮、立即购买流程的电商模式属个人未开放类目        |
| SRC-10 | 微信小程序版本管理文档            | 体验版不产生线上版本                           |
| SRC-11 | 微信支付与虚拟支付规则文档          | 个人主体虚拟支付月限额 10 万元                    |

## §14 边界外不纳入项 X1–X4

| **编号** | **不纳入项**        | **说明**                |
| ------ | --------------- | --------------------- |
| X1     | 主体资格争议          | 并列保留，MUST NOT 表述为资格不足 |
| X2     | 返回体积 6MB 口径     | 不改变 16MB 工程上限         |
| X3     | 内存可调区间          | 不改变 256MB 判定基线        |
| X4     | 函数数 50 / 150 口径 | 以套餐实际配额为准             |

## §15 修订记录

| **版本** | **变更类型** | **变更内容**                                                                                                                                             | **影响范围**                        |
| ------ | -------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------- |
| v1.0   | 初版       | 建立触发条件、前置输入、阶段序列骨架                                                                                                                                   | 全篇                              |
| v1.1   | 增补       | 补入硬约束与验收门禁                                                                                                                                           | §9、§10                          |
| v2.0   | 强化       | 补入十张表数据契约、量化边界、证据目录规范                                                                                                                                | §7、§16                          |
| v3.0   | 合并修正     | 统一主体资格口径；补回 P1–P3 视觉链路；新增 admin\_users；消除 C3 与 P7 裁剪冲突及序值 2/3 与 O3/O4 冲突                                                                             | §5、§6、§7、§8                     |
| v3.1   | 一致性修正    | 新增 G15–G20 承接 R1／R3／R6／R10／R11／R12；G7 改为双向差集并补 D2 四项；P8 entry 与 §10 开篇消除时序悖论；P3 exit 补尺寸异常计数；§12 冲突编号改 K1–K6；新增 C13 门禁强度不降级；R12 补四文件具名；E、K 前缀补登 §0.2 | §0.2、§5、§8、§9、§10、§12、§15、§16.3 |
| v3.1.1 | 收口修正     | G6 判定式改为四类计数；§16.3 一票否决项同步四类并统一为双向差集表述；§16.4 补齐四类计数与资源量化两项；§16.2 补登 E、K 前缀                                                                           | §10、§16.2、§16.3、§16.4、§15       |
| v3.1.2 | 可判定性修正   | R14 增扫描域与排除清单；B5 增同一阶段回退 ≥3 次即终止挂账；§10 增 gate\_result 四值域与 request\_result 分列要求；G14 对齐 R14 扫描域                                                       | §9、§10、§11.2、§15                |
| v3.2   | 增补附录     | 新增 §16.5 记录表头定义：gate\_log 十二列字段与取值域、blocker\_register 十二列字段与取值域、两表一致性约束；§10 写入格式改引 §16.5.1；§16.1 补 gate\_log.md 与 blocker\_register.md；§16.4 补两条自检   | §10、§16.1、§16.4、§16.5、§15       |

## §16 执行附录

### 16.1 证据目录树

```
evidence/
├── gate_log.md
├── blocker_register.md
├── P0/  trigger_check.md  input_readiness.md  scope_declaration.md
├── P1/  screens_manifest.md  prototype.zip
├── P2/  convert_log.md  tabbar_check.md
├── P3/  defect_list.md  screenshots/
├── P4/  contract_review.md
├── P5/  deploy_log.md  cloud_test.md
├── P6/  flow_test.md
├── P7/  module_check.md  review_signoff.md
└── P8/  boundary_check.md  release_boundary.json  self_contained_scan.md
```

证据 MUST 按 `evidence/P{n}/` 归档，MUST 可独立复现，MUST NOT 依赖对话上下文。

### 16.2 术语索引

T 触发条件｜I 前置输入｜S 范围内｜O 范围外｜C 强制条款｜R 硬约束｜D 数据层约束｜G 验收门禁｜B 回退策略｜E 异常判定｜K 冲突与口径登记｜X 边界外｜SRC 来源。术语定义见 §1。

### 16.3 门禁速查

| **阶段** | **关键门禁**    | **一票否决项**                     |
| ------ | ----------- | ----------------------------- |
| P0     | G1–G3       | T 任一为假                        |
| P1–P3  | G4–G6、G9    | 四类缺陷计数非 0                     |
| P4–P5  | G7–G8       | 需求项与数据设计项双向差集 ≠ ∅             |
| P6–P7  | G10、G12     | 状态越过「待支付」                     |
| P8     | G11、G13、G14 | release\_boundary 任一为 true    |
| 交付前    | G15–G20     | R1、R3、R6、R10、R11、R12 任一命中数非 0 |

### 16.4 执行自检清单

- [ ] T1–T5 全真，trigger_check.md 已落盘

- [ ] I1–I11 全就绪，缺失动作已执行

- [ ] O1–O8 全声明为 out_of_scope

- [ ] agent.md ≤2000 字

- [ ] 原型 ZIP 含 screens/ 与 assets/common.css

- [ ] TabBar 为原生且每 tab 二态资源齐备

- [ ] defect_list 四类计数为 0（溢出、错位、尺寸异常、区域不滚动）

- [ ] 云函数内存 256MB，单次返回 ≤16MB

- [ ] env_id 全文仅一处定义，prod 为 not_created

- [ ] 十张表与契约一致，admin_users 五字段齐备

- [ ] 订单状态止于「待支付」

- [ ] 后台八模块可运行，购物车已实现

- [ ] release_boundary 三字段全 false

- [ ] 全文无跨文档引用

- [ ] gate_log 中 G1–G20 各至少一行记录，result 与 gate_result 分列

- [ ] blocker_register 中 status=closed 条目均已填 close_evidence

### 16.5 记录表头定义

`evidence/gate_log.md` 与 `evidence/blocker_register.md` 为强制产物。两表 MUST 按本节列序与取值域输出，MUST NOT 增删列、MUST NOT 合并单元格、MUST NOT 使用多值同格（多值以 `；` 分隔并列于同一格内）；只追加行，MUST NOT 覆盖或删除历史行。

#### 16.5.1 gate\_log.md 字段

| **列序** | **字段**         | **取值域**                        | **缺失处理**                   |
| ------ | -------------- | ------------------------------ | -------------------------- |
| 1      | seq            | 自增正整数                          | 缺失 → 该行未记录                 |
| 2      | gate\_id       | G1–G20                         | 缺失 → 该行未记录                 |
| 3      | stage          | P0–P8，交付前判定填 pre               | 缺失 → 该行未记录                 |
| 4      | condition      | 该门禁判定式原文                       | 缺失 → 该行未记录                 |
| 5      | result         | true／false                     | 缺失即等价 false                |
| 6      | gate\_result   | admit／reject／exclude／terminate | 缺失 → 该行未记录                 |
| 7      | evidence\_path | 仓库相对路径                         | 缺失或路径不存在 → result 强制 false |
| 8      | executor       | AI 编码 Agent 标识                 | 缺失 → 该行未记录                 |
| 9      | reviewer       | 该单人签认                          | 缺失 → 该行未记录                 |
| 10     | ts             | ISO 8601 含时区                   | 缺失 → 该行未记录                 |
| 11     | rollback\_to   | 失败填回退阶段 P0–P8；通过填 `-`          | result=false 且为空 → 该行无效    |
| 12     | note           | 补充说明，可为 `-`                    | 允许为空                       |

行格式示例（示例不构成判定依据）：

`| 17 | G16 | P5 | 云函数内存 256MB；单次返回 ≤16MB，超限计数 = 0 | true | admit | evidence/P5/resource_check.md | agent-01 | 该单人 | 2026-11-23T10:12+08:00 | - | - |`

判定规则：

* result 与 gate\_result MUST 分列；request\_result 如需记录，MUST 另设列并以 `R` 前缀区分，MUST NOT 占用 gate\_result 列。
* 一行一判；同一门禁复判 MUST 新增行，MUST NOT 改写原行。
* G1–G20 每项 MUST 至少一行；缺行即按 false 处理，MUST NOT 以「无记录视为通过」。
* evidence\_path 指向不存在或不可复现的文件时，该行 result MUST NOT 为 true（R10）。

#### 16.5.2 blocker\_register.md 字段

| **列序** | **字段**          | **取值域**             | **缺失处理**            |
| ------ | --------------- | ------------------- | ------------------- |
| 1      | blk\_id         | Blk-1 起自增，不复用、不复位   | 缺失 → 该条无效           |
| 2      | found\_stage    | P0–P8               | 缺失 → 该条无效           |
| 3      | link            | C／R／G／E／B 编号，`；` 分隔 | 缺失 → 该条无效           |
| 4      | description     | 可复现的单句现象描述          | 缺失 → 该条无效           |
| 5      | evidence        | 已产出证据路径，`；` 分隔      | 缺失 → 该条无效           |
| 6      | unfinished      | 未完成项，逐项列举           | 缺失 → 该条无效           |
| 7      | recovery        | 可求值的恢复条件            | 缺失 → 该条无效           |
| 8      | retry\_count    | 该阶段累计回退次数，整数        | 缺失按 0 计             |
| 9      | opened\_ts      | ISO 8601 含时区        | 缺失 → 该条无效           |
| 10     | status          | open／closed         | 缺失即等价 open          |
| 11     | close\_evidence | status=closed 时必填   | 缺失 → status 视为 open |
| 12     | reviewer        | 该单人签认               | 缺失 → 该条无效           |

判定规则：

* status MUST NOT 取「已完成」「已修复」等非本节取值域的字面，MUST NOT 以「已完成」状态进入验收（B5）。
* retry\_count ≥ 3 时 MUST 按 B5 终止挂账，status MUST NOT 置为 closed。
* 启用降级交付（B3）时 MUST 在本表登记降级项与影响面，MUST NOT 仅写入范围声明。
* 任一条目 status=open 时，MUST NOT 在封版交付记录中宣称交付完成。

#### 16.5.3 两表一致性约束

* gate\_log 中任一 result=false 且阻断交付的行，MUST 在 blocker\_register 有对应 open 或 closed 条目，link 列 MUST 含该 gate\_id。
* blocker\_register 中任一 status=open 条目，对应阶段 MUST NOT 进入下游阶段。
* 两表 MUST 与 release\_boundary 三字段一致：gate\_log 无 G13 的 true 行时，submitted 与 published 字段 MUST NOT 为 true（该情形同时被 C4 与 R13 禁止）。

规范的价值不在条款数量，而在每条条款都能被机器判定为 true 或 false。判定不了，就不写进规范。
