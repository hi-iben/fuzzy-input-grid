#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_form2_api.py — M7 直连 API 适配器验收（S4 新口径，§9.2.1）。

Node 直接 require provider-api.js，注入 mock getKey/transport：
A1 key 缺失显式报错（MUST NOT 静默降级）；A2 请求构造含 key/输入；
A3 响应整形过 normalize 得 9 卡；A4 错误/日志零 key 泄露；
A5 默认 local 链路不被污染（createProvider('local') 仍零网络）。
"""
import json
import os
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PROBE = r'''
(function () {
  const out = {};
  function mark(id, ok, err) {
    out[id] = Boolean(ok);
    if (!ok && err !== undefined) out[id + '_err'] = String(err);
  }
  function attempt(id, fn) {
    try { mark(id, fn()); } catch (e) { mark(id, false, (e && e.message) || e); }
  }
  const api = require('./miniprogram/pages/index/provider-api.js');
  const normalize = require('./miniprogram/pages/index/normalize.js');
  const errs = require('./miniprogram/pages/index/errors.js');

  // A1 key 缺失 → PROVIDER_UNAVAILABLE，非静默降级
  attempt('A1', function () {
    const p = api.createApiProvider({ getKey: function () { return null; },
                                      endpoint: 'https://mock.local/v1' });
    let code = null;
    try {
      const r = p.generate({ raw_input: 'x' });
      if (r && typeof r.catch === 'function') {
        r.catch(function (e) { mark('A1_async', e.code === errs.CODES.PROVIDER_UNAVAILABLE); });
      }
    } catch (e) { code = e.code; }
    return code === errs.CODES.PROVIDER_UNAVAILABLE;
  });

  // A2/A3 注入 key + mock transport → 请求构造正确、9 卡过 normalize
  let gotAuth = null, gotBody = null;
  const p = api.createApiProvider({
    getKey: function () { return 'sk-test-do-not-log'; },
    endpoint: 'mock://endpoint/v1',
    transport: function (ep, body, key) {
      gotAuth = key; gotBody = body;
      return Promise.resolve({ choices: [
        { text: '主方案一：明确目标、三步执行、边界与验收口径齐备。' },
        { text: '主方案二：明确目标、三步执行、边界与验收口径齐备。' },
        { text: '主方案三：明确目标、三步执行、边界与验收口径齐备。' }
      ] });
    }
  });
  p.generate({ raw_input: 'API 联调验证' }).then(function (payload) {
    attempt('A2', function () {
      return gotAuth === 'sk-test-do-not-log' &&
             gotBody && gotBody.input === 'API 联调验证' && gotBody.n === 3;
    });
    attempt('A3', function () {
      const rows = normalize.normalize(payload);
      return rows.length === 3 && rows.every(function (r) { return r.slots.length === 3; });
    });
    attempt('A4', function () {
      const s = JSON.stringify(payload);
      return s.indexOf('sk-test-do-not-log') < 0;
    });
    attempt('A5', function () {
      const provider = require('./miniprogram/pages/index/provider.js');
      const local = provider.createProvider('local');
      const pl = local.generate({ raw_input: 'local' });
      return pl.generated_at === 'local-deterministic' && local.kind === 'local';
    });
    process.stdout.write(JSON.stringify(out));
  }).catch(function (e) {
    out.ENV = false; out.ENV_err = String(e && e.message || e);
    process.stdout.write(JSON.stringify(out));
  });
})();
'''

NAMES = {
    "A1": "key 缺失显式报错（PROVIDER_UNAVAILABLE，不静默降级）",
    "A1_async": "key 缺失异步 reject 路径（与 A1 二选一命中）",
    "A2": "请求构造：Authorization 带 key、body 含输入与 n=3",
    "A3": "响应整形：API 回复过 normalize 得 3×3 九卡",
    "A4": "零泄露：payload 不含 key 明文",
    "A5": "默认 local 链路未被污染（确定性替身仍可用）",
}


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
    fails = []
    # A1 与 A1_async 为同一判据的两条路径，命中其一即可
    a1_ok = results.get("A1") is True or results.get("A1_async") is True
    for rid, name in NAMES.items():
        ok = a1_ok if rid.startswith("A1") else (results.get(rid) is True)
        if not ok:
            fails.append(rid)
        print("%-8s %-4s %s%s" % (rid, "PASS" if ok else "FAIL", name,
              " | " + str(results.get(rid + "_err") or results.get(rid)) if not ok else ""))
    print("-" * 64)
    print("RESULT: A-FAIL=%d RC=%d" % (len(fails), 0 if not fails else 1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
