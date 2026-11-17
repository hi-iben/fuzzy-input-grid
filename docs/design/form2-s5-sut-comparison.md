---
title: S5 本地 SUT 与对标记录（T3 · 2026-11-18）
id: fig-form2-s5-sut-comparison
type: report
asset_class: doc
domain: process-governance
status: active
level: v1.0
version: 1.0.0
language: zh-CN
owner: ben
updated_at: 2026-11-18
tags: [S5, SUT矩阵, 对标, FOGGY缺口, 小程序, T3]
---

# S5 本地 SUT 与对标记录（2026-11-18）

## 一、结论前置

S5 三类被测对象均已实跑取证，全部通过：模块级（小程序数据路径）、PC 对照（FOGGY 旧/新）、小程序实例（含本地云函数）。FOGGY 缺口由小程序实例补全，证据可复现。**本轮未启动 S6**（上传与 API 补测未授权）；未提交。

## 二、SUT 矩阵（plan §四）

| # | 被测对象 | 判据 | 实测证据 | 判定 |
|---|---|---|---|---|
| 1 | 模块级（`normalize`／`gesture`／`selection`／M5–M7） | 契约校验、位序、钳制、纯数据出口、数据路径 | `tests/verify_form2_ui.py` → `F2-FAIL=0 RC=0`；`tests/verify_form2_data_path.py` → `D-FAIL=0 RC=0`（D1–D11 全过） | PASS |
| 2 | PC 对照（FOGGY 旧 1.x／新 2.x） | 同输入前后对照、结构可比较 | 仓内 `verify_pc_ui.py` → `U-FAIL=0 RC=0`；仓外新 Skill `verify.py` → `17/17 PASS RC=0`；旧/新契约实测 `pc-ui/1.0`·32 键 → `pc-ui/2.0`·33 键·`definition_holder=runtime` | PASS |
| 3 | 小程序实例（含本地云函数） | `gfig-ui/2.0` 不变、本地无远程调用、云函数同契约 | D5（云函数 Node 直调 payload 过 `normalize()`）、D7（确定性）、D11（运行时模块零远程调用）；页面默认 sample 外观未改 | PASS |
| 4 | FOGGY 缺口 | 依赖／流程／数据流／云函数／API 路径可测 | 见 §三 缺口对照表 | PASS（本地段） |

## 三、FOGGY 缺口对照（T1 R1 的缺口由小程序补全）

| 缺口维度 | FOGGY（PC Skill）覆盖 | 小程序实例覆盖 | 证据 |
|---|---|---|---|
| 依赖 | 四层解耦、模块自检 | 小程序端 M1–M8 依赖 DAG、UI 只调 M5 | T2 §三；`data-source.js` |
| 流程 | 输入→变量→契约→HTML | onLoad→M5→M6/M7→M3→setData→手势/复制 | plan §9.3；D1/D2/D10 |
| 数据流 | 单向派生、不回写 | 数据只向前流，M1 不回写 M5/M6 | T2 §五；D10 |
| 云函数 | 无（本地无远程） | `cloudfunctions/generate` Node 可测、同契约 | D5/D6 |
| API 路径 | 无 | provider cloud 接口形状已定义、本地不启用 | D8（未授权直接拒） |

## 四、真实输入 5 条（指针，不复制）

Stage C 证据 `docs/audit/refactor-stage-c-evidence-20261117.md` §4.1：5 条真实输入（44–71 字）覆盖 6/9/12 三档，新版 5/5 渲染、旧版 5/5 拒渲染；并打出两个真缺陷（反摘要化长度阈值、必填清单不认档位），均已在运行时修复。本 S5 持该指针，MUST NOT 复制原文；Stage A 的「未到位」记录已被 Stage C 取代。

## 五、边界与未闭环

- 设备侧 4 项（REQ-02 长文目视／REQ-03 真机斜滑／REQ-06 剪贴板实读／REQ-07 抓包）属 V 阶段人工保留项，本轮未代判。
- 本地内置模型是确定性替身（与 Stage A 先例一致），非真模型；云端 API 与上传属 S6，未授权。
- S6 上传前须解决云函数相对 require 的打包问题（`provider.js`／`errors.js` 随件或改 npm 依赖），本轮只登记不处理。
- `tests/verify_form2_data_path.py` 已登记 `tests/INDEX.md` #22；是否纳入提交前强制门禁属流程变更，本轮不擅自改 `CONTRIBUTING.md`，作为建议项报 ben。
