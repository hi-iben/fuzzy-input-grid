#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ci_soft_gate.py — CI 软门禁（GitHub 分支保护缺位的补偿层）。

背景：GitHub 免费个人账号的私有仓库不开放 branch protection / rulesets
（API 403 "Upgrade to GitHub Pro or make this repository public"）。
本脚本不替代平台分支保护，只在 CI 层提供三项补偿：

  1. PR 标题 Conventional Commits 校验（阻断，rc=1）
  2. 门禁关键路径变更留痕（rc=0 + ::warning:: 注解）
  3. 直接 push 留痕（rc=0，写入 $GITHUB_STEP_SUMMARY）

Conventional Commits 正则复用 precommit_gate.CC_RE（单一真源，禁止复制）。
本脚本只在 CI 运行，不扩 11 道闸清单、不替代本机 pre-commit 链。

环境变量（由 .github/workflows/commit-gate.yml 注入）：
  FIG_CI_EVENT      push | pull_request | workflow_dispatch
  FIG_PR_TITLE      PR 标题（pull_request 时必填）
  FIG_PR_BASE       PR 目标分支名（pull_request 时必填，用于 git diff）
  FIG_PUSH_BEFORE   push 前 SHA（push 时必填）
  FIG_PUSH_AFTER    push 后 SHA（默认 HEAD）

退出码：0 放行 / 1 拦截 / 2 环境错（fail-loud，MUST NOT 静默放行）
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from precommit_gate import CC_RE
except Exception as exc:  # fail-loud：真源不可读即阻断，不复制正则兜底
    sys.stderr.write("[ENV] 无法从 precommit_gate 导入 CC_RE（真源）: %r\n" % exc)
    sys.exit(2)

PROTECTED = [
    ".github/workflows/",
    ".gitignore",
    "tests/precommit_gate.py",
    "tests/ci_soft_gate.py",
    "tests/hooks/",
    "tests/derived-paths.json",
]


def annotation(level, msg):
    print("::%s::%s" % (level, " ".join(str(msg).split())))


def git_out(args):
    r = subprocess.run(["git"] + args, cwd=ROOT, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError("git %s 失败 rc=%d: %s" % (
            " ".join(args), r.returncode, (r.stderr or "").strip()))
    return r.stdout


def changed_files(event):
    if event == "pull_request":
        base = os.environ.get("FIG_PR_BASE", "").strip()
        if not base:
            raise RuntimeError("FIG_PR_BASE 未注入（pull_request 必填）")
        out = git_out(["diff", "--name-only", "origin/%s...HEAD" % base])
    else:
        before = os.environ.get("FIG_PUSH_BEFORE", "").strip()
        after = os.environ.get("FIG_PUSH_AFTER", "HEAD").strip() or "HEAD"
        if not before or set(before) == {"0"}:
            return None  # 新建分支：无 diff 基线，跳过而非伪造
        out = git_out(["diff", "--name-only", "%s..%s" % (before, after)])
    return [x.strip() for x in out.splitlines() if x.strip()]


def pr_title_check():
    title = os.environ.get("FIG_PR_TITLE", "").strip()
    if not title:
        raise RuntimeError("FIG_PR_TITLE 未注入（pull_request 必填）")
    if CC_RE.match(title):
        print("[OK] PR 标题符合 Conventional Commits: %s" % title)
        return 0
    annotation("error", "PR 标题不符 Conventional Commits: %s" % title)
    sys.stderr.write("[BLOCK] PR 标题：%s\n" % title)
    return 1


def protected_paths_check(files):
    if files is None:
        print("[SKIP] 无 diff 基线（新建分支），跳过门禁关键路径检查")
        return 0
    hits = [p for p in files
            if any(p == t or p.startswith(t) for t in PROTECTED)]
    if not hits:
        print("[OK] 未触及门禁关键路径")
        return 0
    for h in hits:
        annotation("warning",
                   "门禁关键路径变更：%s —— 须复核；禁止借改门禁文件消除告警" % h)
    print("[WARN] 触及门禁关键路径：%s" % ", ".join(hits))
    return 0


def direct_push_notice():
    subject = git_out(["log", "-1", "--format=%s"]).strip()
    summary = os.environ.get("GITHUB_STEP_SUMMARY", "").strip()
    line = ("- main 未启用 GitHub 分支保护（免费个人私有仓限制），本次为直接 push；"
            "CI 是唯一门禁。提交：`%s`\n" % subject)
    if summary:
        with open(summary, "a", encoding="utf-8") as handle:
            handle.write(line)
    print("[INFO] 直接 push 已记入 job summary：%s" % subject)
    return 0


def main():
    event = os.environ.get("FIG_CI_EVENT", "").strip()
    if not event:
        raise RuntimeError("FIG_CI_EVENT 未注入")
    rc = 0
    if event == "pull_request":
        rc |= pr_title_check()
    files = changed_files(event) if event in ("pull_request", "push") else None
    rc |= protected_paths_check(files)
    if event == "push":
        rc |= direct_push_notice()
    return rc


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # fail-loud
        sys.stderr.write("[ENV] CI 软门禁异常（fail-loud）: %r\n" % exc)
        sys.exit(2)
