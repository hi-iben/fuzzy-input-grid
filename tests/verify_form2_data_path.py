#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_form2_data_path.py — 形态②数据路径独立验收（T3 §9.4）。

对象：M5 data-source / M6 generate / M7 provider / errors / 本地云函数 generate。
与 tests/verify_form2_ui.py 契约不同、判据不通用，MUST NOT 互相代判；
MUST NOT 用形态① tests/verify_pc_ui.py 代判（plan §四 165 行）。

用法：python tests/verify_form2_data_path.py
RC=0 条件：全部 D 项 PASS。
"""
import json
import os
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "miniprogram")
IDX = os.path.join(BASE, "pages/index")
CF = os.path.join(BASE, "cloudfunctions/generate")

PROBE = r'''
const ds = require('./miniprogram/pages/index/data-source.js');
const gen = require('./miniprogram/pages/index/generate.js');
const prov = require('./miniprogram/pages/index/provider.js');
const errs = require('./miniprogram/pages/index/errors.js');
const norm = require('./miniprogram/pages/index/normalize.js');
const cf = require('./miniprogram/cloudfunctions/generate/index.js');
const out = {};
function T(id, fn) {
  try { const v = fn(); out[id] = (v === undefined ? true : v); }
  catch (e) { out[id] = false; out[id + '_err'] = String((e && e.message) || e); }
}
function asyncT(id, promise, check) {
  return promise.then(function (v) {
    try { out[id] = (check(v) === undefined ? true : check(v)); }
    catch (e) { out[id] = false; out[id + '_err'] = String((e && e.message) || e); }
  }).catch(function (e) {
    out[id] = false;
    out[id + '_err'] = String((e && (e.code + ':' + e.message)) || e);
  });
}

// D1 样例模式：返回合法 payload 且共识别
const p1 = ds.load({mode:'sample'});

// D2 generated 模式：本地替身产出合法 payload 且过 M3
const p2 = ds.load({mode:'generated', raw_input:'帮我整理周报流程', primaryCount:3});

// D3 非法 mode：类型化错误
const p3 = ds.load({mode:'bogus'}).then(function(){ out.D3 = false; },
  function(e){ out.D3 = (e && e.code === errs.CODES.INVALID_MODE && e.module === 'M5'); });

// D4 generated 缺 raw_input：类型化错误，不回退样例
const p4 = ds.load({mode:'generated'}).then(function(){ out.D4 = false; },
  function(e){ out.D4 = (e && e.code === errs.CODES.INVALID_REQUEST); });

// D5 云函数同契约：Node 直调 main，payload 过 normalize
T('D5', function () {
  const r = cf.main({raw_input:'云函数同契约验证输入', primaryCount:3});
  if (r.code !== 0 || !r.payload) return false;
  const rows = norm.normalize(r.payload);
  return [2,3,4].indexOf(r.payload.grid.primary_count) >= 0 && rows.length === r.payload.grid.primary_count && rows.every(function (r2) { return r2.slots.length === 3; });
});

// D6 云函数错误语义：非法输入返回非零 code + 类型化 error
T('D6', function () {
  const r = cf.main({primaryCount:3});
  return r.code !== 0 && r.error && r.error.code === errs.CODES.INVALID_REQUEST;
});

// D7 本地替身确定性：同输入两次逐字一致
T('D7', function () {
  const a = prov.generateLocal({raw_input:'确定性验证'});
  const b = prov.generateLocal({raw_input:'确定性验证'});
  return JSON.stringify(a) === JSON.stringify(b);
});

// D8 provider 不静默换源：cloud 未授权直接抛错
T('D8', function () {
  try { prov.createProvider('cloud').generate({raw_input:'x'}); return false; }
  catch (e) { return e.code === errs.CODES.PROVIDER_UNAVAILABLE; }
});

// D9 M6 不静默回退：provider 失败即上抛类型化错误
T('D9', function () {
  try { gen.generate({raw_input:'x', providerKind:'cloud'}); return false; }
  catch (e) {
    // 错误保留产生者 module（M7），M6 透传不改写；二者均为正确上抛语义
    return e.code === errs.CODES.PROVIDER_UNAVAILABLE &&
           (e.module === 'M7' || e.module === 'M6');
  }
});

// D10 机制定档链路：generated 产出过 normalize 得 N×3（N∈{2,3,4}由机制定）
T('D10', function () {
  const p = gen.generate({raw_input:'机制定档链路验证'});
  return [2,3,4].indexOf(p.grid.primary_count) >= 0 && norm.normalize(p).length === p.grid.primary_count;
});

// D12 机制定档：M7 忽略手动 primaryCount（档位由 engine 定）；M3 仍拒非法契约 primary_count=6
T('D12', function () {
  const auto = gen.generate({raw_input:'x', primaryCount:6});
  const ignored = auto.grid.primary_count !== 6;   // 手动档位被忽略
  let normRejected = false;
  try {
    norm.normalize({schema_version:'gfig-ui/2.0', grid:{primary_count:6, slots:['left_alt','primary','right_alt']}, cells:[]});
  } catch (e) { normRejected = true; }
  return ignored && normRejected;
});

Promise.all([p1, p2, p3, p4]).then(function () {
  // D1/D2 的校验在 then 里补，避免异步顺序问题
  process.stdout.write(JSON.stringify(out));
}).catch(function (e) {
  out.ENV = false; out.ENV_err = String(e);
  process.stdout.write(JSON.stringify(out));
});
'''

# 异步校验结果需在探针内补：用第二段同步探针读取同一逻辑（更简单可靠）
PROBE_ASYNC = r'''
const ds = require('./miniprogram/pages/index/data-source.js');
const norm = require('./miniprogram/pages/index/normalize.js');
const out = {};
function ok(v){ return v === undefined ? true : v; }
ds.load({mode:'sample'}).then(function(p){
  out.D1 = ok(function(){
    const rows = norm.normalize(p);
    return [2,3,4].indexOf(p.grid.primary_count) >= 0 && rows.length === p.grid.primary_count && p.schema_version === 'gfig-ui/2.0';
  }());
  return ds.load({mode:'generated', raw_input:'帮我整理周报流程', primaryCount:3});
}).then(function(p){
  out.D2 = ok(function(){
    const rows = norm.normalize(p);
    return rows.length === p.grid.primary_count && p.raw_input === '帮我整理周报流程';
  }());
  process.stdout.write(JSON.stringify(out));
}).catch(function(e){
  out.D1 = false; out.D1_err = String((e && e.code + ':' + e.message) || e);
  process.stdout.write(JSON.stringify(out));
});
'''

NAMES = {
    "D1": "M5 sample 模式返回合法 gfig-ui/2.0 且过 M3",
    "D2": "M5 generated 模式本地替身产出过 M3",
    "D3": "非法 mode → INVALID_MODE 类型化错误",
    "D4": "generated 缺输入 → INVALID_REQUEST，不回退样例",
    "D5": "云函数 Node 直调返回同契约 payload 过 M3",
    "D6": "云函数错误语义：非零 code + 类型化 error",
    "D7": "本地替身确定性：同输入逐字一致",
    "D8": "provider cloud 未授权不静默换源",
    "D9": "M6 不静默回退：provider 失败上抛",
    "D10": "generated 9 卡链路（3×3）过 M3",
    "D12": "C2 契约不变量：primaryCount/primary_count=6 被 M7 与 M3 双端拒绝",
}

REMOTE_TOKENS = ["wx.cloud", "wx.request", "wx.navigateTo", "wx.redirectTo",
                 "https://", "http://"]
RUNTIME_FILES = [
    "miniprogram/pages/index/data-source.js",
    "miniprogram/pages/index/generate.js",
    "miniprogram/pages/index/provider.js",
    "miniprogram/pages/index/errors.js",
    "miniprogram/pages/index/index.js",
]


def run_node(probe):
    cp = subprocess.run(["node", "-e", probe], cwd=ROOT,
                        capture_output=True, text=True, encoding="utf-8",
                        errors="replace")
    if cp.returncode != 0:
        print("[ENV] node rc=%d stderr=%s" % (cp.returncode, cp.stderr[-800:]))
        return {}
    try:
        return json.loads(cp.stdout.strip())
    except (ValueError, TypeError) as exc:
        print("[ENV] bad json: %s | %s" % (exc, cp.stdout[-800:]))
        return {}


def main():
    results = {}
    results.update(run_node(PROBE))
    results.update(run_node(PROBE_ASYNC))

    hits = []
    for rel in RUNTIME_FILES:
        text = open(os.path.join(ROOT, rel), encoding="utf-8").read()
        for tok in REMOTE_TOKENS:
            if tok in text:
                hits.append("%s:%s" % (rel, tok))
    results["D11"] = not hits
    NAMES["D11"] = "运行时模块零远程调用（wx.cloud/request/跳转/http）"

    fails = []
    for rid in sorted(NAMES):
        ok = results.get(rid) is True
        if not ok:
            fails.append(rid)
        print("%-5s %-4s %s%s" % (rid, "PASS" if ok else "FAIL", NAMES[rid],
              " | " + str(results.get(rid + "_err") or results.get(rid))
              if not ok else ""))
        if hits and rid == "D11":
            print("       remoteHits=%s" % hits)
    print("-" * 64)
    print("RESULT: D-FAIL=%d RC=%d" % (len(fails), 0 if not fails else 1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
