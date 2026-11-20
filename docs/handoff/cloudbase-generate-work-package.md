---
title: CloudBase generate 最小部署工作包
id: fuzzy-input-grid-cloudbase-generate-work-package
type: runbook
asset_class: doc
domain: cloudbase-ops
status: active
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-20
tags: [CloudBase, 工作包, 云函数, 交接, 可复现]
---

# CloudBase generate 最小部署工作包

> **结论前置**：本件是可交给其他本地 Agent 平台独立执行的工作包。上一轮聊天输出是「执行回执 + 证据报告」，不是工作包：它记录了结果，但没有给出幂等判定、完整命令、失败处理、边界禁令和凭据纪律。其他 Agent 若只拿聊天记录，可理解发生了什么，但不能稳定复现云环境工作。

## 一、定位与边界

### 1.1 本包解决什么

把一个已经确认的云环境问题——`generate` 云端包缺 `vendor/engine/` 且 `vendor/provider.js` 仍 require `../../engine/`——变成可复现的闭环：

```text
只读连通性确认 → 幂等判定 → 必要时最小部署 generate → 只读复测 → 证据回流
```

### 1.2 范围内 / 范围外

| 类别 | 对象 | 本包动作 |
|---|---|---|
| 范围内 | 云函数 `generate` | 同步依赖、gate、必要时部署、下载对比、网关调用 |
| 范围内 | `chat` | 仅只读下载对比，确认未被本包改动 |
| 范围外 | 小程序前端代码包 | 不上传、不预览、不发布 |
| 范围外 | 数据库 / 存储 | 只读连通性验证，不写数据 |
| 范围外 | 审核 / 发布 / 提审 | 不做；纯个人内测 |

### 1.3 执行授权

本包中的部署动作 MUST 在用户已明确要求「只做 generate 最小必要部署」后执行。未获明确授权时，只允许执行只读检查与幂等判定，不得部署。

## 二、前置条件

| 项 | 值 / 路径 |
|---|---|
| 仓库根 | `D:/03_Softwares/Portable/fuzzy-input-grid` |
| 小程序工程 | `D:/03_Softwares/Portable/fuzzy-input-grid/miniprogram` |
| 云环境 ID | `prod-yourproject-d1edkf3f389a566` |
| 微信开发者工具 CLI | `D:/03_Softwares/微信web开发者工具/cli.bat` |
| IDE 服务端口 | `10087` |
| JWT 凭据文件 | `D:/03_Softwares/Portable/prod-yourproject-d.md` |
| 业务网关 | `https://prod-yourproject-d1edkf3f389a566.api.tcloudbasegateway.com` |
| Node / Python | 本机可用 `node`、`python` |

凭据纪律：JWT 只从文件读入内存，MUST NOT 回显、MUST NOT 写入日志、MUST NOT 复制到报告。

## 三、资产角色

| 角色 | 路径 | 说明 |
|---|---|---|
| 真源 | `miniprogram/pages/index/*`、`miniprogram/engine/*` | Agent 编码对象；云函数行为从这里来 |
| 生成端 | [scripts/sync-cloudfunction-deps.js](../../scripts/sync-cloudfunction-deps.js) | 从真源生成自包含 `vendor/`，并把 `../../engine/` 重写为 `./engine/` |
| 派生产物 | `miniprogram/cloudfunctions/generate/vendor/*` | 由生成端产生，禁止手工维护；已登记在 `tests/derived-paths.json` |
| 本地闸 | [tests/verify_cloudfunction_bundle.py](../../tests/verify_cloudfunction_bundle.py) | 校验 vendor 同变换后一致、engine 齐备、自包含、runtime 6/9/12 |
| 云端对比器 | [scripts/verify_cloud_generate_sync.py](../../scripts/verify_cloud_generate_sync.py) | 只读比较云端下载包与本地包，输出 RC |
| 方案背景 | [docs/design/cloudbase-agent-execution-plan.md](../design/cloudbase-agent-execution-plan.md) | CloudBase 全链路方案与云工作对象清单 |

## 四、命令约定

以下命令为 Git Bash 语法；PowerShell 用户可逐条执行带引号的可执行文件路径，参数不变。

```bash
CLI="D:/03_Softwares/微信web开发者工具/cli.bat"
ROOT="D:/03_Softwares/Portable/fuzzy-input-grid"
PROJ="$ROOT/miniprogram"
ENV="prod-yourproject-d1edkf3f389a566"
TMP="$ROOT/.tmp/cloud-compare"
```

非本机执行时，仅替换本节变量（`CLI`、`ROOT`、`PROJ`、`ENV`、`TMP`），路径分隔符按目标平台调整；其余命令不变。

**退出码纪律**：微信开发者工具 CLI 在部署失败时也可能返回 `0`。成功与否 MUST 以输出文本 `success=true` 和后续只读复测为准，MUST NOT 只看退出码。

## 五、执行流程

### 步骤 0 · 只读连通性预检

```bash
"$CLI" islogin --port 10087
"$CLI" cloud env list --port 10087 --project "$PROJ" --lang zh
"$CLI" cloud functions list -e "$ENV" --port 10087 --project "$PROJ" --lang zh
"$CLI" cloud functions info -e "$ENV" -n generate --port 10087 --project "$PROJ" --lang zh
```

期望：登录为 `{"login":true}`；环境列表包含目标 envId；函数列表包含 `generate`；`generate` 状态为 `Active`。

### 步骤 1 · 本地同步与 gate

```bash
node "$ROOT/scripts/sync-cloudfunction-deps.js"
python "$ROOT/tests/verify_cloudfunction_bundle.py"
```

期望：同步器输出 6 deps；bundle gate 输出 `RESULT: BUNDLE-FAIL=0 RC=0`。不满足时停止，不得部署。

### 步骤 2 · 幂等判定

**2a · 下载并做功能比对（只读）**

```bash
mkdir -p "$TMP"
rm -rf "$TMP/generate-before"
"$CLI" cloud functions download -e "$ENV" -n generate \
  -p "$TMP/generate-before" --port 10087 --project "$PROJ" --lang zh
python "$ROOT/scripts/verify_cloud_generate_sync.py" \
  --cloud "$TMP/generate-before" \
  --local "$ROOT/miniprogram/cloudfunctions/generate" \
  --ignore-manifest
```

`--ignore-manifest` 为 functional 模式：比较 8 个功能文件，跳过 `manifest.json` 时间戳漂移。需要字节级判定时另跑 strict（见 2c 口径说明）。

**2b · 只读网关探测**

```bash
python -c '
import json, urllib.request, urllib.error
base="https://prod-yourproject-d1edkf3f389a566.api.tcloudbasegateway.com"
key=open(r"D:/03_Softwares/Portable/prod-yourproject-d.md",encoding="utf-8").read().strip()
body=json.dumps({"raw_input":"idempotency-probe"}).encode("utf-8")
req=urllib.request.Request(base+"/v1/functions/generate",data=body,method="POST",headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"})
with urllib.request.urlopen(req,timeout=30) as r:
    print("HTTP",r.status); print(r.read().decode("utf-8","replace")[:1500])
'
```

期望：HTTP 200 且返回体 `code=0`。此调用只读业务逻辑，不改变云端代码。

**2c · 判定**

| 情况 | 动作 |
|---|---|
| 功能文件全同且 2b `code=0` | 跳过部署，进入步骤 4 复测并只写证据 |
| 任一功能文件不同 | 进入步骤 3 部署 |
| 功能文件全同但 2b 失败 | 不部署；先按 §七 排查网关、凭据与函数状态 |
| 仅 `manifest.json` 不同（strict 模式可见） | 不算功能漂移；是否需要字节级一致由请求方决定 |

口径说明：2a 用 functional，`manifest.json` 不参与；strict 只在需要字节级证据时单独执行。两者差异不代表功能漂移。

### 步骤 3 · 最小必要部署

```bash
"$CLI" cloud functions deploy -e "$ENV" -n generate \
  --port 10087 --project "$PROJ" --lang zh
```

硬约束：

- MUST 带 `-n generate`，MUST NOT 使用会波及全部函数的调用。
- MUST NOT 加 `-r`：`generate/package.json` 无依赖，远端 npm 安装不是最小必要动作。
- MUST NOT 调用前端 `upload`、`preview`、`auto-preview`。
- MUST NOT 部署 `chat`。

若输出包含 `FailedOperation.UpdateFunctionCode / 当前函数处于Updating状态`：先跑步骤 0 的 `info` 确认状态，状态恢复 `Active` 后再重试；MUST NOT 无限重试。

成功判据：输出包含 `generate │ true`，例如 `generate │ true │ 9 │ 22.5 KB`。

### 步骤 4 · 部署后只读复测

```bash
"$CLI" cloud functions info -e "$ENV" -n generate \
  --port 10087 --project "$PROJ" --lang zh

rm -rf "$TMP/generate-after"
"$CLI" cloud functions download -e "$ENV" -n generate \
  -p "$TMP/generate-after" --port 10087 --project "$PROJ" --lang zh

python "$ROOT/scripts/verify_cloud_generate_sync.py" \
  --cloud "$TMP/generate-after" \
  --local "$ROOT/miniprogram/cloudfunctions/generate"
```

严格模式期望：9 个文件 sha 全同，云端 `vendor/provider.js` require 为 `./engine/...`，`RC=0`。

本地直调云端下载包：

```bash
node -e "const c=require('$TMP/generate-after/index.js');const r=c.main({raw_input:'cloud-after'});console.log(JSON.stringify({code:r.code,schema:r.payload&&r.payload.schema_version,cells:r.payload&&r.payload.cells&&r.payload.cells.length}));"
```

期望：`code=0`、`schema=gfig-ui/2.0`、`cells` 属于 `6/9/12`。

### 步骤 5 · 业务网关调用

```bash
python -c '
import json, urllib.request, urllib.error
base="https://prod-yourproject-d1edkf3f389a566.api.tcloudbasegateway.com"
key=open(r"D:/03_Softwares/Portable/prod-yourproject-d.md",encoding="utf-8").read().strip()
body=json.dumps({"raw_input":"work-package-verification"}).encode("utf-8")
req=urllib.request.Request(base+"/v1/functions/generate",data=body,method="POST",headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"})
with urllib.request.urlopen(req,timeout=30) as r:
    print("HTTP",r.status); print(r.read().decode("utf-8","replace")[:1500])
'
```

期望：HTTP 200，返回体 `code=0`，`schema_version=gfig-ui/2.0`，`cells` 属于 `6/9/12`。

### 步骤 6 · 确认 chat 未被改动（必做·只读）

```bash
rm -rf "$TMP/chat-after"
"$CLI" cloud functions download -e "$ENV" -n chat \
  -p "$TMP/chat-after" --port 10087 --project "$PROJ" --lang zh
```

只比较 `chat/index.js`、`chat/package.json` 与本地对应文件 sha；期望一致。此步只读，不部署 `chat`。

## 六、验收判据

| ID | 判据 | 通过标准 |
|---|---|---|
| W1 | 连通性 | env 可见，`generate` Active |
| W2 | 本地闸 | bundle gate `RC=0` |
| W3 | 部署范围 | 只出现 `-n generate`，无前端 upload，无 `-n chat` |
| W4 | 部署结果 | 输出 `generate │ true` |
| W5 | 云端/本地严格一致 | `verify_cloud_generate_sync.py` 严格模式 `RC=0` |
| W6 | 云端下载包直调 | `code=0` + `gfig-ui/2.0` + `6/9/12` |
| W7 | 业务网关 | HTTP 200 + `code=0` |
| W8 | chat 未动 | `chat/index.js`、`chat/package.json` sha 与本地一致 |

## 七、失败处理

| 现象 | 处理 |
|---|---|
| `MODULE_LOAD_FAILED`，详情含 `../../engine/` | 回到步骤 1，重跑同步器与 gate；禁止手改 vendor |
| `FailedOperation.UpdateFunctionCode / Updating` | 查 `info`，状态 Active 后重试一次；不得盲循环 |
| CLI exit=0 但输出 `success=false` | 按失败处理，继续查 `info` 与下载包 |
| 网关 401 | JWT 文件失效或凭据类型错；MUST NOT 改用 `prod-yourproject.md` 的 API Key 硬试 |
| 严格对比仅 manifest 不同 | 功能已同步；是否需要字节级一致由请求方决定 |
| `chat` 与本地不同 | 本包不处理；另起工作包，不得顺手部署 |
| `IDE service port disabled` / 端口未开 | 打开开发者工具「设置 → 安全设置 → 服务端口」，确认端口 `10087`（或改写 `--port`）；重跑步骤 0，不得跳过预检 |
| `islogin=false` | 在开发者工具内完成登录后重跑步骤 0；MUST NOT 改用其他账号或匿名凭据 |
| CLI 不存在或路径变化 | 停止并回报实际路径；MUST NOT 猜测替代命令 |
| JWT 文件不存在或为空 | 停止；MUST NOT 改用 API Key、账号密码或其他凭据顶替 |

## 八、证据回流模板

执行者完成后按此表回填，不得粘贴凭据内容：

| 字段 | 值 |
|---|---|
| 执行日期 |  |
| 幂等判定 | 跳过部署 / 执行部署 |
| 部署输出 |  |
| `generate` info |  |
| 严格同步 verifier RC |  |
| 云端下载包直调结果 |  |
| 网关 HTTP + code |  |
| chat 是否未动 |  |
| 未完成项 / 异常 |  |

## 九、当前状态快照（2026-11-20）

本包对应的实际执行已完成：

- 首次部署遇到 `Updating`，查询 `Active` 后重试成功：`generate │ true │ 9 │ 22.5 KB`。
- 云端下载包与本地 9 文件 sha 全同，严格 verifier 口径一致。
- 云端下载包直调 `code=0 / gfig-ui/2.0 / 6 cells`。
- 业务网关 HTTP 200，`code=0`。
- `chat` 部署后只读对比仍与本地一致。
- 未上传小程序前端包。
- 2026-11-20 18:58 B 窗独立复核：`generate` 为 `Active / Nodejs20.19`；严格 verifier 9 文件全同 `RC=0`；`chat/index.js`、`chat/package.json` 与本地 sha 一致；网关仅做 HEAD 探测（HTTP 401，鉴权端点生效），未执行 POST 复测。证据见 `evidence/cloudbase-20261120/`。

再次执行时，应先走步骤 2 幂等判定；若仍同步，应跳过部署，只刷新证据。
