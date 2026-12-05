#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""precommit_gate.py — 提交前硬闸（local-git-toolchain 契约绑定实例 FIG-001）。

真源：`local-git-toolchain/references/tools/toolchain-spec.md` v1.4.0
§一（钩子三要求：薄壳／防自净成环／fail-loud）／§二（双闸序列＋预跑强制）／§四（留痕分流）。
本文件是**实例**，持有本仓绑定字段（11 道门禁命令、日志落点），MUST NOT 复制契约条文为第二真源。

形态：
  --mode full       add 前主动调用：跑 11 道门禁（含快照刷新写盘）→ 写全功能闸账（预跑凭据）
  --hook            pre-commit 钩子调用：只读。校验预跑凭据 + staged 快照陈旧
                    + 派生/源分离 + 形态②只读回归
  --commit-msg FILE commit-msg 钩子调用：只读。校验提交信息为 Conventional Commits
                    （仅豁免 git 自动生成的 "Merge " 合并提交）
  --post            post-commit 钩子调用：提交后自检 Conventional + 暂存清空

退出码：0 放行／1 拦截／2 环境错（fail-loud，MUST NOT 静默放行）／3 仅子闸使用（SKIP）。
含 SKIP 的闸账只用于 CI，MUST NOT 作为本机预跑凭据（见 prerun_ok）。
闸账与钩子留痕均落 `.workbuddy/audit/`（`.gitignore` 已排除，不进版本控制）。
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIT = os.path.join(ROOT, ".workbuddy", "audit")
GATE_LOG = os.path.join(AUDIT, "precommit-gate-log.jsonl")
HOOK_LOG = os.path.join(AUDIT, "_hook-runs", "precommit-gate-hook-log.jsonl")
DERIVED_PATHS_FILE = os.path.join(ROOT, "tests", "derived-paths.json")


def derived_paths():
    """§9.9 派生路径单一真源；缺失/坏损 fail-loud（MUST NOT 静默放行）。"""
    try:
        with open(DERIVED_PATHS_FILE, encoding="utf-8") as f:
            data = json.load(f)
        paths = data.get("derived")
        if not isinstance(paths, list) or not paths:
            return None
        return set(paths)
    except (OSError, ValueError, TypeError):
        return None

FULL_CHECKS = [
    ["python", "tests/lint_docs.py", "--snapshot"],
    ["python", "tests/verify_pc_ui.py"],
    ["python", "tests/verify_form2_ui.py"],
    ["python", "tests/verify_form2_data_path.py"],
    ["python", "tests/verify_form2_e2e.py"],
    ["python", "tests/verify_form2_input.py"],
    ["python", "tests/verify_form2_api.py"],
    ["python", "tests/verify_fr16.py"],
    ["python", "tests/verify_upload_e2e.py"],
    ["python", "tests/verify_cloudfunction_bundle.py"],
    ["python", "tests/spec/spec_gate.py"],
]
CC_RE = re.compile(r"^(feat|fix|docs|style|refactor|perf|test|build|chore|ci|audit)(\([^)]+\))?: .+")


def run(cmd):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def head_ts():
    r = run(["git", "log", "-1", "--format=%ct"])
    if r.returncode != 0:
        return None
    try:
        return int(r.stdout.strip())
    except (TypeError, ValueError):
        return None


def now():
    return int(time.time()), datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def append_log(path, record):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError as exc:
        sys.stderr.write("[WARN] 闸日志写失败（附属审计，不阻断）: %s\n" % exc)


def full_mode():
    results = []
    for cmd in FULL_CHECKS:
        r = run(cmd)
        results.append({"cmd": " ".join(cmd), "rc": r.returncode})
        if r.returncode not in (0, 3):
            sys.stderr.write("[BLOCK] %s rc=%d\n%s\n" % (
                " ".join(cmd), r.returncode, (r.stdout or "")[-600:]))
    ok = all(x["rc"] in (0, 3) for x in results)
    skipped = [x["cmd"] for x in results if x["rc"] == 3]
    epoch, iso = now()
    record = {
        "ts": iso, "epoch": epoch, "mode": "full",
        "result": "PASS" if ok else "FAIL", "exit": 0 if ok else 1,
        "head_ts": head_ts(), "checks": results,
    }
    if skipped:
        record["skipped"] = skipped
    append_log(GATE_LOG, record)
    if not ok:
        sys.stderr.write("[BLOCK] 全功能闸未通过，MUST 修复后重跑至 EXIT=0 再提交\n")
        return 1
    if skipped:
        print("[OK] 全功能闸通过：%d 道执行、%d 道 SKIP；含 SKIP 的闸账不作本机预跑凭据"
              % (len(results) - len(skipped), len(skipped)))
    else:
        print("[OK] 全功能闸通过：11 道门禁全绿，预跑凭据已写入闸账")
    return 0


def prerun_ok():
    """预跑强制：闸账须有 mode=full & PASS 且 epoch 晚于上次提交时间戳。"""
    ht = head_ts()
    if ht is None:
        sys.stderr.write("[ENV] 无法读取 HEAD 时间戳\n")
        return None
    if not os.path.isfile(GATE_LOG):
        sys.stderr.write("[BLOCK] 无全功能闸账：add 前 MUST 跑 "
                         "python tests/precommit_gate.py --mode full\n")
        return False
    try:
        with open(GATE_LOG, encoding="utf-8") as handle:
            rows = [json.loads(line) for line in handle if line.strip()]
    except (OSError, ValueError) as exc:
        sys.stderr.write("[ENV] 闸账解析失败: %s\n" % exc)
        return None
    valid = [r for r in rows
             if r.get("mode") == "full" and r.get("result") == "PASS"
             and not r.get("skipped")
             and isinstance(r.get("epoch"), int) and r["epoch"] > ht]
    if not valid:
        sys.stderr.write("[BLOCK] 预跑强制未满足：闸账中无晚于 HEAD 的 "
                         "mode=full/PASS 记录；MUST 在 add 前跑全功能闸\n")
    return bool(valid)


def staged_stale():
    a = run(["git", "diff", "--cached", "--name-only"])
    if a.returncode != 0:
        return None
    staged = [x.strip() for x in a.stdout.splitlines() if x.strip()]
    if not staged:
        return []
    b = run(["git", "diff", "--name-only"])
    if b.returncode != 0:
        return None
    dirty = {x.strip() for x in b.stdout.splitlines() if x.strip()}
    return [p for p in staged if p in dirty]


def derived_mixed():
    """检出同批暂存的派生件与源件；返回 (派生数, 源数) 或 None（环境错）。"""
    a = run(["git", "diff", "--cached", "--name-only"])
    if a.returncode != 0:
        return None
    staged = [x.strip() for x in a.stdout.splitlines() if x.strip()]
    derived = derived_paths()
    if derived is None:
        return None
    d = [p for p in staged if p in derived]
    s = [p for p in staged if p not in derived]
    return (len(d), len(s))


def hook_mode():
    pre = prerun_ok()
    if pre is None:
        return 2
    epoch, iso = now()
    if not pre:
        append_log(HOOK_LOG, {"ts": iso, "epoch": epoch, "mode": "hook",
                              "result": "BLOCK", "exit": 1, "reason": "prerun_missing"})
        return 1
    stale = staged_stale()
    if stale is None:
        return 2
    if stale:
        sys.stderr.write("[BLOCK] staged 快照陈旧（暂存后又被修改）: %s\n" % stale)
        append_log(HOOK_LOG, {"ts": iso, "epoch": epoch, "mode": "hook",
                              "result": "BLOCK", "exit": 1, "stale": stale})
        return 1
    mixed = derived_mixed()
    if mixed is None:
        sys.stderr.write("[BLOCK] 派生路径真源缺失/坏损: %s\n" % DERIVED_PATHS_FILE)
        append_log(HOOK_LOG, {"ts": iso, "epoch": epoch, "mode": "hook",
                              "result": "BLOCK", "exit": 1, "reason": "derived_source_bad"})
        return 1
    dcount, scount = mixed
    if dcount > 0 and scount > 0:
        sys.stderr.write("[BLOCK] 派生/源同批暂存（derived=%d source=%d），MUST 分批提交\n" % (
            dcount, scount))
        append_log(HOOK_LOG, {"ts": iso, "epoch": epoch, "mode": "hook",
                              "result": "BLOCK", "exit": 1,
                              "reason": "derived_source_mixed", "derived": dcount,
                              "source": scount})
        return 1
    r = run(["python", "tests/verify_form2_ui.py"])
    if r.returncode != 0:
        sys.stderr.write("[BLOCK] 形态②只读回归失败 rc=%d\n%s\n" % (
            r.returncode, (r.stdout or "")[-600:]))
        append_log(HOOK_LOG, {"ts": iso, "epoch": epoch, "mode": "hook",
                              "result": "BLOCK", "exit": 1, "reason": "form2_regression"})
        return 1
    append_log(HOOK_LOG, {"ts": iso, "epoch": epoch, "mode": "hook",
                          "result": "PASS", "exit": 0, "head_ts": head_ts()})
    print("[OK] pre-commit 只读闸通过：预跑凭据有效 / 快照未陈旧 / 派生源分离 / 形态②回归全绿")
    return 0


def commit_msg_mode(path):
    """commit-msg：只读校验提交信息首行。不合法即拒绝，不做自动改写。"""
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            subject = handle.readline().strip()
    except OSError as exc:
        sys.stderr.write("[ENV] 提交信息文件不可读: %s\n" % exc)
        return 2
    if not subject:
        sys.stderr.write("[BLOCK] 提交信息为空\n")
        return 1
    if subject.startswith("Merge "):  # git 自动生成的合并提交，无人工正文
        print("[OK] commit-msg 放行（git 合并提交）")
        return 0
    if not CC_RE.match(subject):
        sys.stderr.write("[BLOCK] 提交信息不符 Conventional Commits: %s\n" % subject)
        return 1
    print("[OK] commit-msg 通过：%s" % subject)
    return 0


def post_mode():
    r = run(["git", "log", "-1", "--format=%s"])
    if r.returncode != 0:
        sys.stderr.write("[ENV] 无法读取 HEAD 提交信息\n")
        return 2
    subject = r.stdout.strip()
    if not CC_RE.match(subject):
        sys.stderr.write("[FAIL] 最近一条提交信息不符 Conventional Commits: %s\n" % subject)
        return 1
    s = run(["git", "diff", "--cached", "--name-only"])
    if s.returncode != 0:
        return 2
    if s.stdout.strip():
        sys.stderr.write("[FAIL] 暂存未清空: %s\n" % s.stdout.strip())
        return 1
    h = run(["git", "log", "-1", "--oneline"])
    print("[OK] 提交后自检通过：%s（Conventional / 暂存清空）" % h.stdout.strip())
    return 0


def main():
    parser = argparse.ArgumentParser(description="FIG-001 提交前硬闸")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--mode", choices=["full"], help="add 前全功能闸")
    group.add_argument("--hook", action="store_true", help="pre-commit 只读闸")
    group.add_argument("--commit-msg", metavar="FILE", help="commit-msg 钩子：提交信息校验")
    group.add_argument("--post", action="store_true", help="提交后自检")
    args = parser.parse_args()
    try:
        if args.mode == "full":
            return full_mode()
        if args.hook:
            return hook_mode()
        if args.commit_msg:
            return commit_msg_mode(args.commit_msg)
        return post_mode()
    except Exception as exc:  # fail-loud：异常一律非零码阻断
        sys.stderr.write("[ENV] 闸异常（fail-loud）: %r\n" % exc)
        return 2


if __name__ == "__main__":
    sys.exit(main())
