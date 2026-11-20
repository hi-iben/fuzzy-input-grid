#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_form2_ui.py — 形态②（小程序）独立验收（REQ-01～REQ-10 可机检项）。

定位：与 tests/verify_pc_ui.py（形态① pc-ui/1.0）契约不同、判据不通用，
MUST NOT 互相代判。本脚本用 Node 直接驱动小程序真实 JS 模块
（normalize / gesture / selection / sample），并做静态代码审查式扫描。

设备侧判据（真机 45° 斜滑、长文目视、剪贴板实读、运行时抓包）不在本脚本范围，
输出中显式列为 S3 待验，MUST NOT 以本脚本 PASS 冒充全量验收通过。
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
const normalize = require('./miniprogram/pages/index/normalize.js');
const gesture = require('./miniprogram/pages/index/gesture.js');
const selection = require('./miniprogram/pages/index/selection.js');
const sample = require('./miniprogram/pages/index/sample.js');
const out = {};
function ok(cond, msg) { if (!cond) throw new Error(msg); }
function T(id, fn) {
  try { fn(); out[id] = true; }
  catch (e) { out[id] = false; out[id + '_err'] = String((e && e.message) || e); }
}
function touch(x, y) { return { touches: [{ clientX: x, clientY: y }] }; }

T('REQ-01', function () {
  const p = normalize.normalize(sample);
  ok(p.length === sample.grid.primary_count, 'primary rows');
  ok(p.every(function (r) { return r.slots.length === 3; }), '3 slots each');
  const cells = normalize.flatten(p);
  ok(cells.length === 9, '9 cards');
  ok(new Set(cells.map(function (c) { return c.id; })).size === 9, 'unique ids');
  ok(cells.filter(function (c) { return c.is_primary; }).length === 3, '3 primary');
  ok(cells.filter(function (c) { return !c.is_primary; }).length === 6, '6 alt');
});

T('REQ-02', function () {
  const cells = normalize.flatten(normalize.normalize(sample));
  cells.forEach(function (c) {
    ok(c.full_input.length >= 60, 'full text length ' + c.id);
    ok(c.full_input.indexOf('...') < 0 && c.full_input.indexOf('\u2026') < 0,
       'no ellipsis ' + c.id);
  });
});

T('REQ-03', function () {
  let t = gesture.startTouch(touch(100, 100));
  t = gesture.lockAxis(t, touch(120, 80));
  ok(t.axis === 'vertical', '45deg -> vertical');
  const t2 = gesture.lockAxis(t, touch(180, 20));
  ok(t2.axis === 'vertical' && t2.delta === t.delta, 'axis immutable within gesture');
  const n = gesture.applyStep(t2, { primaryIndex: 1, slotIndex: 1, primaryCount: 3 });
  ok(n.primaryIndex === 2 && n.slotIndex === 1, 'only primaryIndex changed');
  let h = gesture.startTouch(touch(100, 100));
  h = gesture.lockAxis(h, touch(80, 100));
  ok(h.axis === 'horizontal', 'horizontal axis');
  const nh = gesture.applyStep(h, { primaryIndex: 1, slotIndex: 1, primaryCount: 3 });
  ok(nh.primaryIndex === 1 && nh.slotIndex === 2, 'only slotIndex changed');
});

T('REQ-04', function () {
  [0, 2].forEach(function (slot) {
    let t = gesture.startTouch(touch(0, 100));
    t = gesture.lockAxis(t, touch(0, 80));
    const n = gesture.applyStep(t, { primaryIndex: 0, slotIndex: slot, primaryCount: 3 });
    ok(n.primaryIndex === 1 && n.slotIndex === 1, 'slotIndex reset from ' + slot);
  });
});

T('REQ-05', function () {
  const low = { primaryIndex: 0, slotIndex: 0, primaryCount: 3 };
  const high = { primaryIndex: 2, slotIndex: 2, primaryCount: 3 };
  let v0 = gesture.startTouch(touch(0, 100));
  v0 = gesture.lockAxis(v0, touch(0, 120));
  ok(gesture.applyStep(v0, low).primaryIndex === 0, 'primary lower clamp');
  let h0 = gesture.startTouch(touch(100, 0));
  h0 = gesture.lockAxis(h0, touch(120, 0));
  ok(gesture.applyStep(h0, low).slotIndex === 0, 'slot lower clamp');
  let v2 = gesture.startTouch(touch(0, 100));
  v2 = gesture.lockAxis(v2, touch(0, 80));
  ok(gesture.applyStep(v2, high).primaryIndex === 2, 'primary upper clamp');
  let h2 = gesture.startTouch(touch(100, 0));
  h2 = gesture.lockAxis(h2, touch(80, 0));
  ok(gesture.applyStep(h2, high).slotIndex === 2, 'slot upper clamp');
});

T('REQ-06', function () {
  const p = normalize.normalize(sample);
  const ctx = { data: { primaries: p, primaryIndex: 0, slotIndex: 1 } };
  const cell = selection.getCurrentSelection(ctx);
  ok(cell && cell.id === 'P1-primary', 'current cell');
  const source = sample.cells.find(function (c) { return c.id === 'P1-primary'; });
  ok(cell.full_input === source.full_input, 'verbatim full_input');
});

T('REQ-08', function () {
  const cells = normalize.flatten(normalize.normalize(sample));
  cells.forEach(function (c) {
    ok(c.content_kind === 'full_input', 'content_kind ' + c.id);
    ok(sample.grid.slots[c.slot_index] === c.slot, 'slot_index order ' + c.id);
  });
  const negatives = [
    ['SCHEMA_VERSION_MISMATCH', function (d) { d.schema_version = 'other/1'; }],
    ['BAD_SLOTS', function (d) { d.grid.slots = ['a', 'b', 'c']; }],
    ['CARD_COUNT_MISMATCH', function (d) { d.cells.pop(); }],
    ['MISSING_CELL', function (d) { d.cells[0].slot = 'unknown_slot'; }],
    ['MISSING_FULL_INPUT', function (d) { d.cells[0].full_input = ''; }],
    ['CONTENT_KIND_MISMATCH', function (d) { d.cells[0].content_kind = 'summary'; }],
    ['SLOT_INDEX_MISMATCH', function (d) { d.cells[0].slot_index = 2; }],
    ['IS_PRIMARY_MISMATCH', function (d) { d.cells[0].is_primary = true; }]
  ];
  negatives.forEach(function (pair) {
    const d = JSON.parse(JSON.stringify(sample));
    pair[1](d);
    let matched = false;
    try { normalize.normalize(d); }
    catch (e) { matched = String(e.message).indexOf(pair[0]) === 0; }
    ok(matched, 'negative ' + pair[0]);
  });
});

T('REQ-10', function () {
  let calls = 0;
  selection.registerSelectionSink(function () { calls += 1; });
  const p = normalize.normalize(sample);
  selection.getCurrentSelection({ data: { primaries: p, primaryIndex: 0, slotIndex: 1 } });
  ok(calls === 0, 'no auto emit on read');
  ok(typeof selection.emitSelection === 'function', 'emitSelection exists');
});

process.stdout.write(JSON.stringify(out));
'''

# G1 扩项（2026-11-19）：核心路径保留为基线，另按目录发现纳入 app 层与所有页面文件，
# 使新增页面自动进入 all_text / REQ-07 / REQ-09 扫描，防「白名单外新页绕过门禁」。
CORE_REL_FILES = [
    "miniprogram/app.js",
    "miniprogram/app.json",
    "miniprogram/app.wxss",
    "miniprogram/sitemap.json",
    "miniprogram/project.config.json",
    "miniprogram/pages/index/index.js",
    "miniprogram/pages/index/index.json",
    "miniprogram/pages/index/index.wxml",
    "miniprogram/pages/index/index.wxss",
    "miniprogram/pages/index/normalize.js",
    "miniprogram/pages/index/gesture.js",
    "miniprogram/pages/index/selection.js",
    "miniprogram/pages/index/sample.js",
]


def discover_rel_files():
    """目录发现：app 层 + pages/* + cloudfunctions/* 全部文件（新增页自动纳入）。

    过滤：隐藏目录（含 .cloudbase 残留）与 private 配置（敏感且非判据对象）。
    白名单外的可见新页 MUST 进入 all_text / REQ-07 / REQ-09 扫描。
    """
    found = set(CORE_REL_FILES)
    for base in ("miniprogram", os.path.join("miniprogram", "pages"),
                 os.path.join("miniprogram", "cloudfunctions")):
        abs_base = os.path.join(ROOT, base)
        if not os.path.isdir(abs_base):
            continue
        for dirpath, dirs, names in os.walk(abs_base):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            for name in names:
                if name.startswith(".") or "private.config" in name:
                    continue
                rel = os.path.relpath(os.path.join(dirpath, name), ROOT).replace(os.sep, "/")
                found.add(rel)
    return sorted(found)


REL_FILES = discover_rel_files()

PC_FIELD_RE = re.compile(
    r"RAW_INPUT|DIAGNOSIS_TEXT|FALLBACK_TEXT|RISK_TEXT|GUIDE_TABLE|DEFAULT_CELL|"
    r"FUZZY_LEVEL|FUZZY_CLASS|ROW_[A-D]|COL_[0-9]|C_[A-D][0-9]|gficp-dashiju-vars")


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as handle:
        return handle.read()


def main():
    results = []

    def rec(rid, ok, detail):
        results.append((rid, bool(ok), detail))

    cp = subprocess.run(["node", "-e", PROBE], cwd=ROOT, capture_output=True,
                        text=True, encoding="utf-8", errors="replace")
    if cp.returncode != 0:
        print("[ENV] node probe failed rc=%d" % cp.returncode)
        print((cp.stdout or "")[-2000:])
        print((cp.stderr or "")[-2000:])
        return 2
    try:
        probe = json.loads(cp.stdout.strip())
    except (ValueError, TypeError) as exc:
        print("[ENV] node probe output is not JSON: %s" % exc)
        print((cp.stdout or "")[-2000:])
        return 2

    def runtime(rid):
        return probe.get(rid) is True, (probe.get(rid + "_err") or "node runtime assertion")

    missing = [r for r in REL_FILES if not os.path.isfile(os.path.join(ROOT, r))]
    rec("S2/skeleton", not missing, "missing=%s" % (missing or "∅"))
    if missing:
        for rid, _, _ in results:
            print(rid)
        print("RESULT: F2-FAIL=1 RC=1")
        return 1

    wxml = read("miniprogram/pages/index/index.wxml")
    wxss = read("miniprogram/pages/index/index.wxss")
    index_js = read("miniprogram/pages/index/index.js")
    selection_js = read("miniprogram/pages/index/selection.js")
    code_text = wxml + wxss + index_js + selection_js
    all_text = "".join(read(r) for r in REL_FILES)
    app_json = json.loads(read("miniprogram/app.json"))

    for rid in ("REQ-01", "REQ-03", "REQ-04", "REQ-05", "REQ-06", "REQ-08"):
        ok, detail = runtime(rid)
        rec(rid, ok, detail)

    r02_runtime, r02_err = runtime("REQ-02")
    r02_static = ("textarea" in wxml and "bindinput=\"onContentEdit\"" in wxml
                  and "scroll-y" in wxml and "view_axis" in wxml
                  and not re.search(r"line-clamp|text-overflow|ellipsis", code_text))
    rec("REQ-02", r02_runtime and r02_static,
        "data-layer=%s; structure=%s%s" % (
            r02_runtime, r02_static, "" if r02_runtime else " | " + r02_err))

    buttons = len(re.findall(r"<button\b", wxml))
    # v2.0.0（REQ-14）：REQ-07 的「无下游调用/跳转」只约束结果页（index 层），
    # 输入页生成成功后 wx.redirectTo 到结果页属允许且必需（自动跳转）。
    result_files = [r for r in REL_FILES if r.startswith("miniprogram/pages/index/")]
    result_text = "".join(read(r) for r in result_files)
    network = [w for w in ("wx.request", "wx.navigateTo", "wx.redirectTo",
                           "wx.navigateToMiniProgram", "http://", "https://")
               if w in result_text]
    r07 = (buttons == 1 and "复制当前内容" in wxml and "下一步" not in wxml
           and not network)
    rec("REQ-07", r07,
        "buttons=%d; copyButton=%s; noNext=%s; resultNetworkHits=%s; scannedFiles=%d" % (
            buttons, "复制当前内容" in wxml, "下一步" not in wxml, network or "∅",
            len(REL_FILES)))
    # REQ-14（v2.0.0 新增）：input 生成成功即自动跳结果页
    input_js = read("miniprogram/pages/input/input.js")
    rec("REQ-14", "wx.redirectTo" in input_js and "/pages/index/index" in input_js,
        "autoRedirect=%s" % ("wx.redirectTo" in input_js))

    pc_hits = sorted(set(PC_FIELD_RE.findall(all_text)))
    ui_forbidden = ["诊断", "决策建议", "兜底", "误读风险", "模糊度徽章"]
# v3 机制引擎：engine/ 是机制层（诊断/兜底/风险照常运行但不进入视图），
    # REQ-09 只约束「界面无九宫格之外 UI」，故扫描视图层文件、排除机制层。
    # 云函数是实现层而非视图层，其源码注释与 vendor/engine 副本不构成界面元素；
    # 界面约束由 app + pages 视图文件保证，故整体排除 cloudfunctions/。
    view_files = [r for r in REL_FILES
                  if not r.startswith("miniprogram/engine/")
                  and not r.startswith("miniprogram/cloudfunctions/")]
    view_text = "".join(read(r) for r in view_files)
    ui_hits = [w for w in ui_forbidden if w in view_text]
    rec("REQ-09", not pc_hits and not ui_hits,
        "pcFieldHits=%s; uiHits=%s; viewFiles=%d" % (
            pc_hits or "∅", ui_hits or "∅", len(view_files)))

    r10_runtime, r10_err = runtime("REQ-10")
    r10_static = (not re.search(r"emitSelection\s*\(", index_js)
                  and "emitSelection" in selection_js
                  and all(w not in wxml for w in
                          ("emitSelection", "getCurrentSelection", "registerSelectionSink")))
    rec("REQ-10", r10_runtime and r10_static,
        "noAutoEmit=%s; noUIBinding=%s%s" % (
            r10_runtime, r10_static, "" if r10_runtime else " | " + r10_err))

    rec("G2/renderer", app_json.get("renderer") == "webview",
        "app.json renderer=%s" % app_json.get("renderer"))

    fails = [rid for rid, ok, _ in results if not ok]
    for rid, ok, detail in results:
        print("%-14s %-4s %s" % (rid, "PASS" if ok else "FAIL", detail))
    print("DEVICE-SIDE PENDING (S3): REQ-02 长文目视 / REQ-03 真机 45° 斜滑 / "
          "REQ-06 剪贴板实读 / REQ-07 运行时抓包")
    print("RESULT: F2-FAIL=%d RC=%d" % (len(fails), 0 if not fails else 1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
