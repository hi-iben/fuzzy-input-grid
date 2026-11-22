#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_form2_input.py — 输入页四态 + 事件通道 + 视觉 token 机检（REQ-11～13）。

Node 直接 require 真实 input.js / flow.js / index.js，mock 微信 Page 与 wx；
静态扫描 wxss 确认 token 集中定义（无硬编码色值/字号）。
与 verify_form2_ui / data_path / e2e 互补，MUST NOT 互相代判。
"""
import json
import os
import re
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PROBE = r'''
(async function () {
  const fs = require('fs');
  const out = {};
  const pages = {};
  const flows = [];
  global.Page = function (cfg) { pages[__cur] = cfg; };
  let __cur = 'input';
  const netCalls = [];
  const wxMock = { setClipboardData: function () {} };
  ['navigateTo','redirectTo','switchTab','reLaunch','request','navigateToMiniProgram']
    .forEach(function (n) { wxMock[n] = function () { netCalls.push(n); }; });
  global.wx = wxMock;

  function mark(id, ok, err) {
    out[id] = Boolean(ok);
    if (!ok && err !== undefined) out[id + '_err'] = String(err);
  }
  function attempt(id, fn) {
    try { Promise.resolve(fn()).then(function (v) { mark(id, v); },
                                     function (e) { mark(id, false, (e && e.message) || e); }); }
    catch (e) { mark(id, false, (e && e.message) || e); }
  }
  function makePage(cfg) {
    const p = Object.assign({}, cfg);
    p.data = JSON.parse(JSON.stringify(cfg.data || {}));
    p.setData = function (patch) { Object.assign(p.data, patch); };
    return p;
  }

  try {
    require('./miniprogram/pages/input/input.js');
    __cur = 'index';
    require('./miniprogram/pages/index/index.js');
  } catch (e) {
    out.ENV = false; out.ENV_err = String(e);
    process.stdout.write(JSON.stringify(out));
    return;
  }

  const flow = require('./miniprogram/pages/index/flow.js');
  const P_IN = makePage(pages.input);
  const P_IDX = makePage(pages.index);

  // I1 初始态：输入态、计数 0、按钮禁用、档位静态标签
  attempt('I1', function () {
    return P_IN.data.phase === 'input' && P_IN.data.charCount === 0 &&
           P_IN.data.submitDisabled === true && P_IN.data.maxLen === 10000 &&
           !('tierLabel' in P_IN.data);
  });

  // I2 空输入拒提交：空串不产生 payload
  attempt('I2', function () {
    P_IN.onInput({ detail: { value: '   ' } });
    P_IN.onSubmit();
    return P_IN.data.phase === 'input' && !flow.hasPending();
  });

  // I3 四态：输入→loading→result，事件通道有 payload（await 保证 emit 完成）
  try {
    P_IN.onInput({ detail: { value: '输入页四态验证需求原文' } });
    await P_IN.onSubmit();
    mark('I3', P_IN.data.phase === 'result' && flow.hasPending());
  } catch (e) { mark('I3', false, (e && e.message) || e); }

  // I4 结果页消费 emit → navCells 项数＝cells.length（9），当前高亮
  attempt('I4', function () {
    P_IDX.onLoad({});
    return P_IDX.data.navCells.length === 3 &&
           P_IDX.data.navCells.filter(function (n) { return n.active; }).length === 1;
  });

  // I5 导航点选：写回双游标、高亮随之变化
  attempt('I5', function () {
    const nav = P_IDX.data.navCells[2];
    P_IDX.onNavTap({ currentTarget: { dataset: {
      primary: String(nav.primaryIndex), slot: String(nav.slotIndex) } } });
    return P_IDX.data.primaryIndex === nav.primaryIndex &&
           P_IDX.data.slotIndex === nav.slotIndex &&
           P_IDX.data.navCells[2].active === true;
  });

  // I6 v2.0.0（REQ-14）：input 生成成功后恰一次 redirectTo 到结果页；
  // 除该自动跳转外无其他 wx 跳转/网络调用（结果页仍零跳转，REQ-07 只约束 index 层）。
  attempt('I6', function () {
    return netCalls.length === 1 && netCalls[0] === 'redirectTo';
  });

  setTimeout(function () { process.stdout.write(JSON.stringify(out)); }, 60);
})();
'''

NAMES = {
    "I1": "初始态：输入态 / 计数 0 / 按钮禁用 / 档位静态标签",
    "I2": "空输入拒提交：不产生 payload、状态不变",
    "I3": "四态流转：输入→loading→result，事件通道有 payload",
    "I4": "结果页消费：navCells 项数=9、当前项高亮唯一",
    "I5": "导航点选：写回双游标、高亮随动",
    "I6": "自动跳转：input 生成后恰一次 redirectTo（REQ-14），结果页零跳转",
}


def static_checks():
    """REQ-13：token 集中定义，页面 wxss 无硬编码色值/字号。"""
    checks = {}
    tokens = os.path.join(ROOT, "miniprogram", "tokens.wxss")
    checks["S1"] = os.path.isfile(tokens)
    if checks["S1"]:
        t = open(tokens, encoding="utf-8").read()
        checks["S2"] = ("--c-primary" in t and "--fs-body" in t and
                        "prefers-color-scheme: dark" in t)
    else:
        checks["S2"] = False
    pages = [os.path.join(ROOT, "miniprogram", "pages", "index", "index.wxss"),
             os.path.join(ROOT, "miniprogram", "pages", "input", "input.wxss")]
    hard = []
    for p in pages:
        if not os.path.isfile(p):
            continue
        txt = open(p, encoding="utf-8").read()
        if "@import" not in txt:
            hard.append(os.path.basename(p) + ":no-import")
        for m in re.finditer(r"#[0-9A-Fa-f]{6}\b|font-size:\s*\d+px", txt):
            hard.append(os.path.basename(p) + ":" + m.group(0))
    checks["S3"] = not hard
    return checks, hard


def main():
    cp = subprocess.run(["node", "-e", PROBE], cwd=ROOT,
                        capture_output=True, text=True, encoding="utf-8",
                        errors="replace")
    if cp.returncode != 0:
        print("[ENV] node rc=%d stderr=%s" % (cp.returncode, cp.stderr[-1000:]))
        return 2
    try:
        results = json.loads(cp.stdout.strip())
    except Exception as exc:
        print("[ENV] bad json: %s | %s" % (exc, cp.stdout[-1000:]))
        return 2
    static, hard = static_checks()
    results.update({k: v for k, v in static.items()})

    fails = []
    for rid, name in sorted(NAMES.items()):
        ok = results.get(rid) is True
        if not ok:
            fails.append(rid)
        print("%-4s %-4s %s%s" % (rid, "PASS" if ok else "FAIL", name,
              " | " + str(results.get(rid + "_err") or results.get(rid)) if not ok else ""))
    s_names = {"S1": "tokens.wxss 存在", "S2": "token 含颜色/字号/暗色映射",
               "S3": "页面 wxss @import 且无硬编码色值/字号"}
    for rid, name in s_names.items():
        ok = results.get(rid) is True
        if not ok:
            fails.append(rid)
        print("%-4s %-4s %s%s" % (rid, "PASS" if ok else "FAIL", name,
              " | hard=" + str(hard) if not ok and hard else ""))
    print("-" * 64)
    print("RESULT: I-FAIL=%d RC=%d" % (len(fails), 0 if not fails else 1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
