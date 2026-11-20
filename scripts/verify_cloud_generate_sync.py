#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_cloud_generate_sync.py — compare downloaded cloud generate with local bundle.

Read-only verifier. It NEVER deploys, uploads, or reads credentials.
Use it after `cloud functions download -n generate` to decide whether the cloud
function artifact matches the local self-contained bundle.

Exit code:
  0 = synchronized (all checked files match, require paths are self-contained)
  1 = drift or missing file
"""
import argparse
import hashlib
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_LOCAL = os.path.join(ROOT, "miniprogram", "cloudfunctions", "generate")
DEFAULT_CLOUD = os.path.join(ROOT, ".tmp", "cloud-compare", "generate-after")

FILES = [
    "index.js",
    "package.json",
    "vendor/provider.js",
    "vendor/errors.js",
    "vendor/provider-api.js",
    "vendor/manifest.json",
    "vendor/engine/engine.js",
    "vendor/engine/projector.js",
    "vendor/engine/selftest.js",
]
FUNCTIONAL_FILES = [x for x in FILES if not x.endswith("manifest.json")]
BAD_REQUIRES = ("../../engine/", "../../pages/index/")


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def require_paths(path):
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    return sorted(set(re.findall(r"require\(['\"]([^'\"]+)['\"]\)", text)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cloud", default=DEFAULT_CLOUD, help="downloaded cloud function directory")
    ap.add_argument("--local", default=DEFAULT_LOCAL, help="local cloudfunctions/generate directory")
    ap.add_argument("--ignore-manifest", action="store_true",
                    help="functional comparison: skip vendor/manifest.json timestamp-only drift")
    args = ap.parse_args()

    files = FUNCTIONAL_FILES if args.ignore_manifest else FILES
    fails = []
    print("CLOUD:", args.cloud)
    print("LOCAL:", args.local)
    print("MODE:", "functional" if args.ignore_manifest else "strict")
    print("-" * 72)

    for rel in files:
        cloud = os.path.join(args.cloud, rel)
        local = os.path.join(args.local, rel)
        if not os.path.isfile(cloud):
            fails.append("cloud missing: " + rel)
            print("FAIL %-34s cloud missing" % rel)
            continue
        if not os.path.isfile(local):
            fails.append("local missing: " + rel)
            print("FAIL %-34s local missing" % rel)
            continue
        ch, lh = sha(cloud), sha(local)
        same = ch == lh
        if not same:
            fails.append("drift: " + rel)
        print("%-4s %-34s cloud=%s local=%s" % (
            "PASS" if same else "FAIL", rel, ch[:12], lh[:12]))

    for label, base in (("cloud", args.cloud), ("local", args.local)):
        provider = os.path.join(base, "vendor", "provider.js")
        reqs = require_paths(provider)
        bad = [r for r in reqs if any(token in r for token in BAD_REQUIRES)]
        if bad:
            fails.append("%s bad requires: %s" % (label, ", ".join(bad)))
        print("%-4s %s vendor/provider.js requires=%s" % (
            "PASS" if not bad else "FAIL", label, ",".join(reqs) or "(none)"))

    print("-" * 72)
    print("RESULT: SYNC-FAIL=%d RC=%d" % (len(fails), 1 if fails else 0))
    if fails:
        for item in fails:
            print("  - " + item)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
