#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_form2_e2e.py — 设备侧 4 项（REQ-02/03/06/07）机器可测部分的 E2E。

方法：Node mock 微信运行时（全局 Page + wx.*），require 真实
miniprogram/pages/index/index.js，驱动 onLoad → 手势 → 复制全链路；
wx 网络/跳转 API 全部 trap；WXML/WXSS 结构断言。无新依赖
（符合框架 §七 L108 不在 V 阶段引入新工具）。

边界：只证机器可证层，MUST NOT 冒充真机目视/触屏/跨应用粘贴/DevTools 抓包。
与 verify_form2_ui.py / verify_form2_data_path.py 判据不同，MUST NOT 互代。

用法：python tests/verify_form2_e2e.py ；RC=0 条件：全部 E 项 PASS。
"""
import json
import os
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PROBE = r'''
(async function () {
  const fs = require('fs');
  let pageCfg = null;
  const clipboard = [];
  const netCalls = [];
  const out = {};

  // --- mock 微信运行时：Page 捕获配置，wx.* trap 网络/跳转/剪贴板 ---
  global.Page = function (cfg) { pageCfg = cfg; };
  const NET_APIS = ['request', 'navigateTo', 'redirectTo', 'navigateToMiniProgram',
                    'switchTab', 'reLaunch', 'getLocation', 'requestSubscribeMessage',
                    'login', 'getUserInfo'];
  const wxMock = { setClipboardData: function (o) { clipboard.push(o && o.data); } };
  NET_APIS.forEach(function (n) { wxMock[n] = function () { netCalls.push(n); }; });
  global.wx = wxMock;

  function mark(id, ok, err) {
    out[id] = Boolean(ok);
    if (!ok && err !== undefined) out[id + '_err'] = String(err);
  }
  function attempt(id, fn) {
    try { mark(id, fn()); } catch (e) { mark(id, false, (e && e.message) || e); }
  }
  function makePage() {
    const p = Object.assign({}, pageCfg);
    p.data = JSON.parse(JSON.stringify(pageCfg.data || {}));
    p.setData = function (patch) { Object.assign(p.data, patch); };
    return p;
  }

  try {
    require('./miniprogram/pages/index/index.js');
  } catch (e) {
    out.ENV = false; out.ENV_err = String(e);
    process.stdout.write(JSON.stringify(out));
    return;
  }

  // E1/E2：两条数据路径全链路（await 保证 data 就绪）
  const pSample = makePage();
  const pGenerated = makePage();
  await pSample.loadPayload({ mode: 'sample' });
  await pGenerated.loadPayload({ mode: 'generated', raw_input: 'E2E 全链路验证输入', primaryCount: 3 });

  attempt('E1', function () {
    return pSample.data.primaries.length === 3 &&
           pSample.data.primaries.every(function (r) { return r.slots.length === 3; }) &&
           pSample.data.primaryCount === 3 && pSample.data.loadError === null;
  });
  attempt('E2', function () {
    return pGenerated.data.primaries.length === 3 &&
           pGenerated.data.primaries.every(function (r) { return r.slots.length === 3; }) &&
           pGenerated.data.primaryCount === 3 &&
           pGenerated.data.loadError === null && pGenerated.data.loading === false;
  });

  // E3 REQ-02 数据层：9 卡全文无省略号
  attempt('E3', function () {
    const norm = require('./miniprogram/pages/index/normalize.js');
    const sample = require('./miniprogram/pages/index/sample.js');
    const cells = norm.flatten(norm.normalize(sample));
    return cells.length === 9 && cells.every(function (c) {
      return c.full_input.length >= 60 &&
             c.full_input.indexOf('...') < 0 &&
             c.full_input.indexOf('\u2026') < 0;
    });
  });

  // E4 REQ-02 结构：完整原文 + scroll-y + user-select + 无截断 CSS
  attempt('E4', function () {
    const wxml = fs.readFileSync('./miniprogram/pages/index/index.wxml', 'utf8');
    const wxss = fs.readFileSync('./miniprogram/pages/index/index.wxss', 'utf8');
    return wxml.indexOf('\u5b8c\u6574\u539f\u6587') >= 0 &&
           wxml.indexOf('scroll-y') >= 0 && wxml.indexOf('user-select') >= 0 &&
           !/line-clamp|text-overflow|ellipsis|-webkit-line-clamp/.test(wxss);
  });

  // E5 REQ-03 45° 斜滑：一次手势只改 primaryIndex，slotIndex 归 1
  attempt('E5', function () {
    const p = makePage();
    p.data = JSON.parse(JSON.stringify(pSample.data));
    p.onTouchStart({ touches: [{ clientX: 100, clientY: 100 }] });
    p.onTouchMove({ touches: [{ clientX: 120, clientY: 80 }] }); // dx=20 dy=-20
    p.onTouchEnd();
    return p.data.primaryIndex === 1 && p.data.slotIndex === 1;
  });

  // E6 REQ-03 横向滑：只改 slotIndex
  attempt('E6', function () {
    const p = makePage();
    p.data = JSON.parse(JSON.stringify(pSample.data));
    p.onTouchStart({ touches: [{ clientX: 100, clientY: 100 }] });
    p.onTouchMove({ touches: [{ clientX: 80, clientY: 100 }] });
    p.onTouchEnd();
    return p.data.slotIndex === 2 && p.data.primaryIndex === 0;
  });

  // E7 REQ-03 锁轴不可变
  attempt('E7', function () {
    const g = require('./miniprogram/pages/index/gesture.js');
    const t0 = g.startTouch({ touches: [{ clientX: 0, clientY: 0 }] });
    const t1 = g.lockAxis(t0, { touches: [{ clientX: 20, clientY: -20 }] });
    const t2 = g.lockAxis(t1, { touches: [{ clientX: -100, clientY: 100 }] });
    return t1.axis === 'vertical' && t2.axis === t1.axis && t2.delta === t1.delta;
  });

  // E8 REQ-03 钳制：首末不回绕
  attempt('E8', function () {
    const g = require('./miniprogram/pages/index/gesture.js');
    const high = { primaryIndex: 2, slotIndex: 2, primaryCount: 3 };
    const up = g.lockAxis(g.startTouch({ touches: [{ clientX: 0, clientY: 100 }] }),
                          { touches: [{ clientX: 0, clientY: 80 }] });
    const n = g.applyStep(up, high);
    const left = g.lockAxis(g.startTouch({ touches: [{ clientX: 100, clientY: 0 }] }),
                            { touches: [{ clientX: 80, clientY: 0 }] });
    const m = g.applyStep(left, high);
    return n.primaryIndex === 2 && n.slotIndex === 1 &&
           m.slotIndex === 2 && m.primaryIndex === 2;
  });

  // E9 REQ-06 复制：9 卡逐字一致（clipboard trap）
  attempt('E9', function () {
    const p = makePage();
    p.data = JSON.parse(JSON.stringify(pSample.data));
    clipboard.length = 0;
    let ok = true;
    for (let i = 0; i < 3; i++) {
      for (let j = 0; j < 3; j++) {
        p.setData({ primaryIndex: i, slotIndex: j });
        const cell = p.currentCell();
        p.onCopy();
        if (!cell || clipboard[clipboard.length - 1] !== cell.full_input) ok = false;
      }
    }
    return ok && clipboard.length === 9;
  });

  // E10 REQ-07 网络：全链路 wx 网络/跳转零调用
  attempt('E10', function () { return netCalls.length === 0; });

  // E11 REQ-07 结构：1 按钮 + 复制文案 + 无「下一步」
  attempt('E11', function () {
    const wxml = fs.readFileSync('./miniprogram/pages/index/index.wxml', 'utf8');
    return (wxml.match(/<button\b/g) || []).length === 1 &&
           wxml.indexOf('\u590d\u5236\u5f53\u524d\u5185\u5bb9') >= 0 &&
           wxml.indexOf('\u4e0b\u4e00\u6b65') < 0;
  });

  // E12 失败边界：generated 缺输入 → 类型化错误、不渲染半成品
  try {
    const p = makePage();
    await p.loadPayload({ mode: 'generated' });
    mark('E12', !!(p.data.loadError && p.data.loadError.code === 'INVALID_REQUEST' &&
                   p.data.primaries.length === 0));
  } catch (e) { mark('E12', false, (e && e.message) || e); }

  process.stdout.write(JSON.stringify(out));
})();
'''

NAMES = {
    "E1": "sample 全链路：onLoad → 3×3 九卡 + 无错误",
    "E2": "generated 全链路：本地替身 → 3×3 九卡",
    "E3": "REQ-02 数据层：9 卡 full_input 足长且无省略号",
    "E4": "REQ-02 结构：完整原文字样 + scroll-y + user-select + 无截断 CSS",
    "E5": "REQ-03 45° 斜滑：只改 primaryIndex、slotIndex 归 1",
    "E6": "REQ-03 横向滑：只改 slotIndex、primaryIndex 不变",
    "E7": "REQ-03 锁轴不可变：同手势二次 lockAxis 不改判",
    "E8": "REQ-03 钳制：首末位不回绕",
    "E9": "REQ-06 复制：9 卡逐字一致（clipboard trap）",
    "E10": "REQ-07 网络：全链路 wx 网络/跳转 API 零调用",
    "E11": "REQ-07 结构：1 个按钮 + 复制文案 + 无下一步",
    "E12": "失败边界：generated 缺输入 → 类型化错误、不渲染半成品",
}


def main():
    cp = subprocess.run(["node", "-e", PROBE], cwd=ROOT,
                        capture_output=True, text=True, encoding="utf-8",
                        errors="replace")
    if cp.returncode != 0:
        print("[ENV] node rc=%d stderr=%s" % (cp.returncode, cp.stderr[-1200:]))
        return 2
    try:
        results = json.loads(cp.stdout.strip())
    except Exception as exc:
        print("[ENV] bad json: %s | %s" % (exc, cp.stdout[-1200:]))
        return 2

    fails = []
    for rid in sorted(NAMES, key=lambda x: int(x[1:])):
        ok = results.get(rid) is True
        if not ok:
            fails.append(rid)
        detail = (" | " + str(results.get(rid + "_err") or results.get(rid))) if not ok else ""
        print("%-4s %-4s %s%s" % (rid, "PASS" if ok else "FAIL", NAMES[rid], detail))
    if results.get("ENV") is False:
        print("ENV_ERR=%s" % results.get("ENV_err"))
        return 2
    print("-" * 66)
    print("RESULT: E-FAIL=%d RC=%d" % (len(fails), 0 if not fails else 1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
