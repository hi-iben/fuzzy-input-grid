#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_cloudfunction_bundle.py — 云函数自包含包一致性闸（S6 部署前置）。

判据：cloudfunctions/generate/vendor/ 下依赖与真源按「同步脚本的确定变换」一致；
index.js 不再 require 真源相对路径；vendor/engine/ 完整存在；Node 直调返回
gfig-ui/2.0 且 6/9/12 卡弹性。防止 vendor 副本漂移导致云端部署后行为与本地不一致。
MUST NOT 靠手工维护 vendor 副本。

注意：provider.js 真源含 require('../../engine/...')，同步到 vendor 时由
scripts/sync-cloudfunction-deps.js 重写为 './engine/...'，故本闸对 provider.js
采用「真源同变换后」sha256 比对，不做裸字节比对。
"""
import hashlib
import json
import os
import re
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "miniprogram", "pages", "index")
SRC_ENGINE = os.path.join(ROOT, "miniprogram", "engine")
VENDOR = os.path.join(ROOT, "miniprogram", "cloudfunctions", "generate", "vendor")
VENDOR_ENGINE = os.path.join(VENDOR, "engine")
INDEX = os.path.join(ROOT, "miniprogram", "cloudfunctions", "generate", "index.js")
DEPS = ["provider.js", "errors.js", "provider-api.js"]
ENGINE_DEPS = ["engine.js", "projector.js", "selftest.js"]
ENGINE_REQUIRE_REWRITE = re.compile(r"\.\.\/\.\.\/engine/")


def sha_bytes(buf):
    return hashlib.sha256(buf).hexdigest()


def sha_file(p):
    with open(p, "rb") as f:
        return sha_bytes(f.read())


def expected_vendor_bytes(name):
    src = os.path.join(SRC, name)
    with open(src, "rb") as f:
        raw = f.read()
    if name == "provider.js":
        text = raw.decode("utf-8")
        text = ENGINE_REQUIRE_REWRITE.sub("./engine/", text)
        return text.encode("utf-8")
    return raw


def main():
    fails = []

    for name in DEPS:
        v = os.path.join(VENDOR, name)
        if not os.path.isfile(v):
            fails.append("vendor/%s missing" % name)
            print("FAIL vendor/%s missing" % name)
            continue
        exp = expected_vendor_bytes(name)
        actual = open(v, "rb").read()
        ok = sha_bytes(exp) == sha_bytes(actual)
        if not ok:
            fails.append("vendor/%s drift" % name)
        print("%-4s vendor/%s sha=%s" % ("PASS" if ok else "FAIL", name, sha_file(v)[:12]))

    for name in ENGINE_DEPS:
        s = os.path.join(SRC_ENGINE, name)
        v = os.path.join(VENDOR_ENGINE, name)
        if not os.path.isfile(v):
            fails.append("vendor/engine/%s missing" % name)
            print("FAIL vendor/engine/%s missing" % name)
            continue
        ok = os.path.isfile(s) and sha_file(s) == sha_file(v)
        if not ok:
            fails.append("vendor/engine/%s drift" % name)
        print("%-4s vendor/engine/%s sha=%s" % ("PASS" if ok else "FAIL", name, sha_file(v)[:12]))

    idx = open(INDEX, encoding="utf-8").read()
    self_contained = ("./vendor/provider.js" in idx and
                      "../../pages/index/" not in idx and
                      "../../engine/" not in idx)
    if not self_contained:
        fails.append("index.js not self-contained")
    print("%-4s index.js self-contained" % ("PASS" if self_contained else "FAIL"))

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
                      and d.get("cells") in (6, 9, 12))
        except Exception:
            run_ok = False
    if not run_ok:
        fails.append("bundle runtime")
    print("%-4s bundle runtime 6/9/12 gfig-ui/2.0" % ("PASS" if run_ok else "FAIL"))

    print("-" * 64)
    print("RESULT: BUNDLE-FAIL=%d RC=%d" % (len(fails), 0 if not fails else 1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
