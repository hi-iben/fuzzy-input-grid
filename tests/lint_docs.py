#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
仓内最小 lint（可复跑，stdlib-only）
=====================================
说明：原 `lint.py` 与「17 WARN 基线」不在仓内、无法复现（见 ADR-002 §二 D5），
本脚本是仓内重建的最小 lint，不声称复现旧基线；以 RC=0 / 0 ERROR / 0 WARN 为目标。

用法:
    python tests/lint_docs.py              # 打印结果，RC=0 通过
    python tests/lint_docs.py --snapshot  # 同时写 tests/lint-output.snapshot.md

检查项:
    L01 frontmatter 12 字段（asset_class / status / updated_at 等）
    L02 双编号引用 （§<数字>   （应写「（见 §x.x）」）
    L03 K2 索引：声明数 == docs/ 下 .md 数 == 台账行数
    L04 计数口径：「7 份硬编码 HTML / 7 份硬编码页」零命中
    L05 §2.1 形态②限定句存在
    L06 markdown 相对链接悬空 0
    L07 指针台账 / 契约 / ADR-002 / tests 台账 齐备
    L08 过程性资产不残留活跃目录（tests/_out 除外，属生成物）
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FM_FIELDS = ["title", "id", "type", "asset_class", "domain", "status",
             "level", "version", "language", "owner", "updated_at", "tags"]

errors, warns, notes = [], [], []


def read(p):
    return p.read_text(encoding="utf-8")


def md_files():
    out = [ROOT / "docs" / "INDEX.md"]
    out += sorted((ROOT / "docs").rglob("*.md"))
    out += [ROOT / "engine" / "README.md"]
    for name in ["README.md", "CHANGELOG.md", "CONTRIBUTING.md", "INSTANCE.md"]:
        out.append(ROOT / name)
    out.append(ROOT / "tests" / "INDEX.md")
    return [p for p in dict.fromkeys(out) if p.exists()]


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, flags=re.DOTALL)
    if not m:
        return None
    d = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            d[k.strip()] = v.strip()
    return d


def main(snapshot=False):
    files = md_files()
    notes.append("扫描 .md 资产 %d 份" % len(files))

    # 存量豁免清单：按 CONTRIBUTING.md / docs/INDEX.md 的「迁移存量正文不改」纪律，
    # 以下文件不在本轮治理范围。豁免必须**显式登记并打印**，不得静默跳过。
    fm_exempt = {
        "README.md": "仓根入口文件，按仓内约定无 frontmatter",
        "CHANGELOG.md": "Keep a Changelog 格式",
        "CONTRIBUTING.md": "仓根贡献纪律文件，按仓内约定无 frontmatter",
        "docs/compliance/SUBMISSION-TEXT-CHECKLIST.md": "P0 迁移存量（四份缺口判据真值源），正文与 frontmatter 不改",
        "docs/decisions/ADR-001-license-posture.md": "P1 既有决策档，缺 asset_class/version，属存量不回改",
        "docs/design/gficp-abstraction-model.md": "D 类迁移存量报告，frontmatter 不改",
    }
    fm_exempt_dirs = {"research": "docs/research/ 迁移存量（8 篇），按 D 类约定正文与 frontmatter 不改"}
    double_num_exempt = {
        "concept-model.md": "8 处（§数字）为存量正文，按 D 类约定不回改",
        "context-analysis-2026-08-26.md": "2 处为历史正文，按 D 类约定不回改",
    }

    # L01
    exempted = []
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        if rel in fm_exempt:
            exempted.append("%s(%s)" % (rel, fm_exempt[rel]))
            continue
        if any(part in fm_exempt_dirs for part in p.parts):
            exempted.append("%s(%s)" % (rel, "docs/research 迁移存量"))
            continue
        fm = frontmatter(read(p))
        if fm is None:
            errors.append("L01 %s: 缺 frontmatter" % rel)
            continue
        missing = [f for f in FM_FIELDS if not fm.get(f)]
        if missing:
            errors.append("L01 %s: frontmatter 缺字段 %s" % (rel, ",".join(missing)))
    notes.append("L01 frontmatter 12 字段检查完成；存量豁免 %d 份：%s" % (
        len(exempted), ", ".join(sorted(exempted))))

    # L02（双编号）：本轮治理范围内零容忍；存量显式登记豁免
    hits, exempt_hits = [], []
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        for i, line in enumerate(read(p).splitlines(), 1):
            if re.search(r"（§\d", line):
                if p.name in double_num_exempt:
                    exempt_hits.append("%s:%d" % (rel, i))
                else:
                    hits.append("%s:%d" % (rel, i))
    if hits:
        errors.append("L02 本轮治理范围双编号命中: %s" % ", ".join(hits))
    notes.append("L02 治理范围命中 %d（要求 0）；存量豁免 %d 处：%s" % (
        len(hits), len(exempt_hits), ", ".join(exempt_hits) or "∅"))
    notes.append("L02 存量豁免理由: %s" % "; ".join(
        "%s → %s" % (k, v) for k, v in double_num_exempt.items()))

    # L03
    idx = read(ROOT / "docs/INDEX.md")
    m = re.search(r"登记条目：\*\*(\d+)\*\*", idx)
    declared = int(m.group(1)) if m else -1
    actual = len(list((ROOT / "docs").rglob("*.md")))
    rows = len(re.findall(r"^\| \d+ \|", idx, flags=re.M))
    if not (declared == actual == rows):
        errors.append("L03 K2 计数不一致: 声明=%d 实测=%d 表行=%d" % (
            declared, actual, rows))
    notes.append("L03 K2 声明=%d 实测=%d 表行=%d" % (declared, actual, rows))

    # L04
    bad_terms = ["7 份硬编码 HTML", "7 份硬编码页", "7 份 `gficp-*.html`"]
    bad = []
    for p in files:
        for term in bad_terms:
            if term in read(p):
                bad.append("%s: %s" % (p.relative_to(ROOT).as_posix(), term))
    if bad:
        warns.append("L04 计数口径残留: %s" % "; ".join(bad))
    htmls = list((ROOT / "tests/fixtures").glob("*.html"))
    jsons = list((ROOT / "tests/fixtures").glob("*.json"))
    notes.append("L04 fixtures 实测 %d HTML + %d JSON" % (len(htmls), len(jsons)))

    # L05
    spec = read(ROOT / "docs/design/miniprogram-ui-spec.md")
    if "此禁用仅对形态 ②（小程序）成立" not in spec:
        errors.append("L05 §2.1 形态②限定句缺失")
    notes.append("L05 §2.1 限定句存在")

    # L06
    dangling = []
    for p in files:
        for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", read(p)):
            if target.startswith(("http://", "https://", "#")):
                continue
            clean = target.split("#")[0]
            if not clean:
                continue
            if not (p.parent / clean).exists():
                dangling.append("%s -> %s" % (p.relative_to(ROOT).as_posix(), target))
    if dangling:
        errors.append("L06 悬空链接 %d: %s" % (len(dangling), "; ".join(dangling[:8])))
    notes.append("L06 悬空链接 %d" % len(dangling))

    # L07
    required = [
        "docs/decisions/ADR-002-pc-skill-asset-placement.md",
        "docs/design/pc-ui-contract.md",
        "docs/design/asset-pointer-inventory.md",
        "tests/INDEX.md",
        "tests/verify_pc_ui.py",
        "tests/lint_docs.py",
        "tests/evidence-a1-a7.md",
        "tests/evidence-pointer-audit.md",
        "tests/evidence-manifest.md",
        "tests/evidence/pc-ui-a.html",
        "tests/evidence/pc-ui-b.html",
    ]
    missing_files = [x for x in required if not (ROOT / x).exists()]
    if missing_files:
        errors.append("L07 必备资产缺失: %s" % ", ".join(missing_files))
    notes.append("L07 必备资产齐备 %d/%d" % (
        len(required) - len(missing_files), len(required)))

    # L08
    stray = [p for p in (ROOT / "tests").rglob("*")
             if p.is_file() and p.name.startswith("_")
             and "_out" not in p.parts]
    if stray:
        warns.append("L08 活跃目录过程性文件: %s" % ", ".join(
            p.relative_to(ROOT).as_posix() for p in stray))
    notes.append("L08 过程性资产检查完成")

    lines = ["# lint 输出快照（由 tests/lint_docs.py 生成，勿手改）", ""]
    lines.append("RESULT: RC=%d / %d ERROR / %d WARN" % (
        1 if errors else 0, len(errors), len(warns)))
    lines.append("")
    lines.append("## NOTES")
    lines += ["- " + x for x in notes]
    lines.append("")
    lines.append("## ERRORS")
    lines += ["- " + x for x in errors] or ["- (none)"]
    lines.append("")
    lines.append("## WARNS")
    lines += ["- " + x for x in warns] or ["- (none)"]
    lines.append("")
    lines.append("## 口径声明")
    lines.append("- 原 `lint.py` 不在仓内，「17 WARN 基线」不可复现、已按 ADR-002 §二 D5 作废。")
    lines.append("- 本快照只依赖仓内文件与 Python 标准库，第三方执行 "
                 "`python tests/lint_docs.py --snapshot` 应得到逐字相同结果。")
    out = "\n".join(lines) + "\n"

    if snapshot:
        (ROOT / "tests/lint-output.snapshot.md").write_text(
            out, encoding="utf-8", newline="\n")
    print(out)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main("--snapshot" in sys.argv))
