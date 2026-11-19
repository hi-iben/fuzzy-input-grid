#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_cloudfunction_bundle.py — 云函数自包含包一致性闸（S6 部署前置）。

判据：cloudfunctions/generate/vendor/ 下三个依赖与真源 pages/index/ 逐字节一致
（sha256 比对）；index.js 不再 require 真源相对路径。防止 vendor 副本漂移导致
云端部署后行为与本地不一致。MUST NOT 靠手工维护 vendor。
"""
import hashlib
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "miniprogram", "pages", "index")
VENDOR = os.path.join(ROOT, "miniprogram", "cloudfunctions", "generate", "vendor")
INDEX = os.path.join(ROOT, "miniprogram", "cloudfunctions", "generate", "index.js")
DEPS = ["provider.js", "errors.js", "provider-api.js"]


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main():
    fails = []
    for name in DEPS:
        s, v = os.path.join(SRC, name), os.path.join(VENDOR, name)
        if not os.path.isfile(v):
            fails.append("vendor/%s missing" % name)
            print("FAIL vendor/%s missing" % name)
            continue
        ok = sha(s) == sha(v)
        if not ok:
            fails.append("vendor/%s drift" % name)
        print("%-4s vendor/%s sha=%s" % ("PASS" if ok else "FAIL", name, sha(v)[:12]))

    idx = open(INDEX, encoding="utf-8").read()
    self_contained = ("./vendor/provider.js" in idx and
                      "../../pages/index/" not in idx)
    if not self_contained:
        fails.append("index.js not self-contained")
    print("%-4s index.js self-contained" % ("PASS" if self_contained else "FAIL"))

    # 自包含可运行：Node 直调返回 9 卡 gfig-ui/2.0
    import subprocess
    import json
    probe = ("const c=require('./miniprogram/cloudfunctions/generate/index.js');"
             "const r=c.main({raw_input:'bundle-gate'});"
             "process.stdout.write(JSON.stringify({code:r.code,"
             "schema:r.payload&&r.payload.schema_version,"
             "cells:r.payload&&r.payload.cells.length}));")
    cp = subprocess.run(["node", "-e", probe], cwd=ROOT,
                        capture_output=True, text=True, encoding="utf-8")
    run_ok = False
    if cp.returncode == 0:
        try:
            d = json.loads(cp.stdout.strip())
            run_ok = (d.get("code") == 0 and d.get("schema") == "gfig-ui/2.0"
                      and d.get("cells") == 9)
        except Exception:
            run_ok = False
    if not run_ok:
        fails.append("bundle runtime")
    print("%-4s bundle runtime 9-card gfig-ui/2.0" % ("PASS" if run_ok else "FAIL"))

    print("-" * 64)
    print("RESULT: BUNDLE-FAIL=%d RC=%d" % (len(fails), 0 if not fails else 1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
