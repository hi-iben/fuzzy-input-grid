#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
形态① 垂直切片 · 19 项断言（可复跑，stdlib-only，只依赖仓内文件）
====================================================================
用法:
    python tests/verify_pc_grid.py                 # 跑断言并比对 golden
    python tests/verify_pc_grid.py --update-golden # 重新生成 golden 基线

断言清单（逐一列明于 tests/INDEX.md §二），分组:
    G1 V01-V06 契约与规格
    G2 V07-V13 垂直切片主证据（改数据 -> 输出改变）
    G3 V14-V17 鲁棒与安全
    G4 V18-V19 治理与漂移
RC=0 表示 19 项全过；任何 FAIL 使 RC=1。SKIP 只用于仓外可选校验并显式打印。
"""
import argparse
import hashlib
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FX = ROOT / "tests" / "fixtures" / "pc-grid"
RENDER = FX / "render_pc_grid.py"
TPL = FX / "template.html"
CONTRACT = ROOT / "docs" / "design" / "pc-grid-contract.md"
ADR = ROOT / "docs" / "decisions" / "ADR-002-pc-skill-asset-placement.md"
SPEC = ROOT / "docs" / "design" / "miniprogram-ui-spec.md"

K = ["PCG_SCHEMA_VERSION", "PCG_TITLE", "PCG_UPDATED_AT"] + [
    "PCG_CELL_%d" % i for i in range(1, 10)]

S1 = {  # gfig-ui/2.0
    "schema_version", "raw_input", "generated_at", "grid", "primary_count",
    "slots", "cells", "id", "primary_index", "slot", "slot_index",
    "is_primary", "label", "full_input", "content_kind",
}
S2 = {  # 旧 38 键（render.py SCHEMA）
    "RAW_INPUT", "UPDATED_AT", "FUZZY_LEVEL", "FUZZY_CLASS", "GRID_SIZE_CLASS",
    "DIAGNOSIS_TEXT", "ROW_A", "ROW_B", "ROW_C", "ROW_D",
    "COL_1", "COL_2", "COL_3", "COL_4", "COL_4_VISIBLE", "DEFAULT_CELL",
    "GUIDE_TITLE", "GUIDE_TABLE", "FALLBACK_TITLE", "FALLBACK_TEXT",
    "RISK_TITLE", "RISK_TEXT",
} | {"C_%s%d" % (r, c) for r in "ABCD" for c in range(1, 5)}
S3_KEYS = None  # 由 tests/fixtures/gficp-dashiju-vars.json 实际读取

OLD_SECTIONS = ["输入诊断", "决策建议", "兜底自答", "误读风险", "模糊度徽章"]
PLACEHOLDER_RE = re.compile(r"\{\{([A-Z0-9_]+)\}\}")

results = []


def check(aid, name, fn):
    try:
        ok, detail = fn()
        if not isinstance(ok, bool):
            ok, detail = False, "断言返回值非 bool"
    except Exception as e:  # noqa: BLE001
        ok, detail = False, "%s: %s" % (type(e).__name__, e)
    results.append((aid, name, ok, detail or ""))
    return ok


def read(path):
    return path.read_text(encoding="utf-8")


def run_render(data_path, output_path, extra=None):
    cmd = [sys.executable, str(RENDER), "--data", str(data_path),
           "--template", str(TPL), "--output", str(output_path)]
    if extra:
        cmd += extra
    return subprocess.run(cmd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def strip_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, flags=re.DOTALL)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def main(update_golden=False):
    # ---- G1 契约与规格 ----
    check("V01", "契约文档存在且 frontmatter 完整（status/version/owner/updated_at）",
          lambda: (CONTRACT.exists() and all(
              frontmatter(read(CONTRACT)).get(k) for k in
              ["title", "id", "type", "asset_class", "domain", "status",
               "level", "version", "language", "owner", "updated_at", "tags"])
           and frontmatter(read(CONTRACT)).get("status") == "active",
           "docs/design/pc-grid-contract.md"))

    check("V02", "ADR-002 已 accepted 且四项决策齐备",
          lambda: (ADR.exists()
                   and frontmatter(read(ADR)).get("status") == "accepted"
                   and all(x in read(ADR) for x in ["D-A②", "D-B②", "D-C②", "D-D①"]),
                   "docs/decisions/ADR-002-pc-skill-asset-placement.md"))

    def v03():
        a = json.loads(read(FX / "data-a.json"))
        b = json.loads(read(FX / "data-b.json"))
        ok = (a.get("schema_version") == "pc-grid/1.0"
              and a.get("PCG_SCHEMA_VERSION") == "pc-grid/1.0"
              and b.get("schema_version") == "pc-grid/1.0"
              and "pc-grid/1.0" in read(CONTRACT)
              and a.get("schema_version") != "gfig-ui/2.0")
        return ok, "值域隔离 pc-grid/1.0 != gfig-ui/2.0"

    check("V03", "schema_version 命名空间隔离（含 PCG_SCHEMA_VERSION 同值）", v03)

    def v04():
        global S3_KEYS
        S3_KEYS = set(json.loads(read(ROOT / "tests/fixtures/gficp-dashiju-vars.json")).keys())
        inter = set(K) & (S2 | S3_KEYS)
        return not inter, "K∩(S2∪S3)=%s；S2=%d S3=%d" % (
            sorted(inter) or "∅", len(S2), len(S3_KEYS))

    check("V04", "三向无交叉①：PC 占位符键 ∩ 旧 38 键 / 旧 30 键 = ∅", v04)

    def v05():
        inter_k = set(K) & S1
        business = {"PCG_SCHEMA_VERSION", "PCG_TITLE", "PCG_UPDATED_AT"} | {
            "PCG_CELL_%d" % i for i in range(1, 10)}
        inter_f = business & (S1 | S2 | (S3_KEYS or set()))
        return not inter_k and not inter_f, "K∩S1=%s；F∩三集合=%s" % (
            sorted(inter_k) or "∅", sorted(inter_f) or "∅")

    check("V05", "三向无交叉②：K ∩ S1 = ∅ 且业务字段名 ∩ 三集合 = ∅", v05)

    check("V06", "命名空间前缀：12 键全部 PCG_ 开头且无重复",
          lambda: (len(K) == 12 and len(set(K)) == 12
                   and all(k.startswith("PCG_") for k in K), "键数=%d" % len(K)))

    # ---- G2 垂直切片主证据 ----
    def v07():
        p = subprocess.run([sys.executable, str(RENDER), "--schema"],
                           capture_output=True, text=True, encoding="utf-8")
        got = [x for x in p.stdout.splitlines() if x.strip()]
        return p.returncode == 0 and got == K, "--schema RC=%d，输出 %d 键" % (
            p.returncode, len(got))

    check("V07", "渲染器 --schema 输出与契约 12 键逐字一致", v07)

    def v08():
        t = strip_comments(read(TPL))
        found = set(PLACEHOLDER_RE.findall(t))
        leftovers = PLACEHOLDER_RE.findall(t)
        return (len(leftovers) > 0 and found == set(K)
                and all("{{%s}}" % k in t for k in K),
                "模板活占位符 %d 个，集合与 K 一致" % len(leftovers))

    check("V08", "模板为活占位符模板：占位符集合 == K 且 > 0", v08)

    def v09():
        t = read(TPL)
        bad = [s for s in OLD_SECTIONS if s in t]
        old_keys = [k for k in S2 if "{{%s}}" % k in t]
        return not bad and not old_keys, "旧 5 区块命中=%s；旧键占位符=%s" % (
            bad or "∅", old_keys or "∅")

    check("V09", "模板无旧 5 区块、无旧 38 键占位符", v09)

    def v10():
        a = json.loads(read(FX / "data-a.json"))
        b = json.loads(read(FX / "data-b.json"))
        diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
        return diff == ["PCG_CELL_5"], "差异键=%s" % diff

    check("V10", "两份数据仅 PCG_CELL_5 不同（受控变量）", v10)

    tmp = FX / "_out"
    tmp.mkdir(exist_ok=True)
    pa, pb = tmp / "a.html", tmp / "b.html"
    ra, rb = run_render(FX / "data-a.json", pa), run_render(FX / "data-b.json", pb)
    ta, tb = read(pa) if pa.exists() else "", read(pb) if pb.exists() else ""

    check("V11", "两份数据渲染 RC=0 且两份 HTML 字节不同 ← 主证据",
          lambda: (ra.returncode == 0 and rb.returncode == 0 and ta != tb,
                   "RC=%d/%d，长度=%d/%d" % (ra.returncode, rb.returncode,
                                            len(ta), len(tb))))

    def v12():
        import html as _html
        a5 = _html.escape(json.loads(read(FX / "data-a.json"))["PCG_CELL_5"], quote=True)
        b5 = _html.escape(json.loads(read(FX / "data-b.json"))["PCG_CELL_5"], quote=True)
        return (tb.replace(b5, a5) == ta and b5 != a5,
                "把 B 的 CELL_5 换回 A 值后与 A 逐字相等 → 差异仅落占位符位")

    check("V12", "差异仅落在 PCG_CELL_5 占位符位（差分定位）", v12)

    def v13():
        ga, gb = FX / "golden-a.html", FX / "golden-b.html"
        if update_golden:
            ga.write_text(ta, encoding="utf-8", newline="\n")
            gb.write_text(tb, encoding="utf-8", newline="\n")
            return True, "已生成 golden-a.html / golden-b.html"
        return (ga.exists() and gb.exists()
                and read(ga) == ta and read(gb) == tb,
                "golden 逐字比对（确定性产物）")

    check("V13", "golden 产物逐字比对（第三方可复核）", v13)

    # ---- G3 鲁棒与安全 ----
    def v14():
        left = PLACEHOLDER_RE.findall(strip_comments(ta)) + PLACEHOLDER_RE.findall(
            strip_comments(tb))
        return not left, "去注释后残留占位符=%s" % (sorted(set(left)) or "∅")

    check("V14", "渲染后残留占位符 = 0（去 HTML 注释）", v14)

    def v15():
        import html as _html
        raw = json.loads(read(FX / "data-b.json"))["PCG_CELL_5"]
        esc = _html.escape(raw, quote=True)
        return (esc in tb and raw not in tb
                and "<script>" not in tb
                and "&lt;" in esc and "&gt;" in esc and "&amp;" in esc
                and "&quot;" in esc and "&#x27;" in esc,
                "五个危险字符均转义，输出无裸 <script>")

    check("V15", "HTML 转义生效（< > & \" ' 全部实体化）", v15)

    def v16():
        probe = json.loads(read(FX / "data-a.json"))
        del probe["PCG_CELL_9"]
        p = tmp / "probe.json"
        p.write_text(json.dumps(probe, ensure_ascii=False), encoding="utf-8")
        r = run_render(p, tmp / "probe.html")
        return "WARN" in r.stderr and "PCG_CELL_9" in r.stderr, \
            "删一键后 stderr 含漏填告警"

    check("V16", "关键占位符漏填告警可触发（不静默丢弃）", v16)

    def v17():
        p2 = tmp / "a2.html"
        run_render(FX / "data-a.json", p2)
        return read(p2) == ta, "同一 data + 同一 template 两次渲染字节相同"

    check("V17", "输出确定性（无时间戳注入）", v17)

    # ---- G4 治理与漂移 ----
    def v18():
        s = read(SPEC)
        idx = read(ROOT / "docs/INDEX.md")
        chg = read(ROOT / "CHANGELOG.md")
        rdm = read(ROOT / "README.md")
        conds = {
            "§2.1 形态②限定": "此禁用仅对形态 ②（小程序）成立" in s
                              and "与 PC 端切断（MUST NOT）" in s,
            "6 HTML + 1 JSON 计数": "6 份硬编码 HTML" in s and "1 份 30 键变量 JSON" in s,
            "无错误计数": "7 份硬编码 HTML" not in s and "7 份硬编码页" not in s,
            "双编号零命中": not re.search(r"（§\d", s),
            "0.7.0 修订记录": "| **0.7.0**" in s,
            "P1/P2 优先级": "P1" in s and "P2" in s and "非技术依赖" in s,
            "D-C 新写模板": "新写模板" in s and "模板**新写**" not in s,
            "指针台账": (ROOT / "docs/design/asset-pointer-inventory.md").exists()
                        and "asset-pointer-inventory" in s,
            "tests 台账": (ROOT / "tests/INDEX.md").exists(),
            "lint 快照": (ROOT / "tests/lint-output.snapshot.md").exists(),
            "CHANGELOG 登记": "pc-grid/1.0" in chg and "ADR-002" in chg,
            "README 同步": "pc-grid-contract" in rdm and "ADR-002" in rdm,
            "索引元数据": "updated_at: 2026-11-10" in idx,
        }
        bad = [k for k, v in conds.items() if not v]
        return not bad, "通过 %d/%d；未过=%s" % (
            len(conds) - len(bad), len(conds), bad or "∅")

    check("V18", "全文漂移收口：§2.1/计数/双编号/0.7.0/P1P2/元数据/同步", v18)

    def v19():
        idx = read(ROOT / "docs/INDEX.md")
        m = re.search(r"登记条目：\*\*(\d+)\*\*", idx)
        declared = int(m.group(1)) if m else -1
        actual = len(list((ROOT / "docs").rglob("*.md")))
        rows = len(re.findall(r"^\| \d+ \|", idx, flags=re.M))
        tests_index = read(ROOT / "tests/INDEX.md")
        ok = (declared == actual == rows
              and "19 项断言" in tests_index
              and "sha-256" in tests_index.lower()
              and (ROOT / "tests/lint_docs.py").exists())
        detail = "K2 声明=%d 实测=%d 表行=%d" % (declared, actual, rows)
        # 仓外可选校验：不存在时显式 SKIP，不伪装通过、不阻断第三方复跑
        ext = pathlib.Path.home() / ".workbuddy/skills/gficp-grid/render.py"
        if ext.exists():
            digest = hashlib.sha256(ext.read_bytes()).hexdigest()
            detail += "；旧 render.py sha256=%s（台账比对见 tests/INDEX.md）" % digest[:12]
        else:
            detail += "；仓外旧 render.py 不可达 → SKIP（符合零仓外依赖约定）"
        return ok, detail

    check("V19", "K2 计数一致 + 断言/lint/台账齐备（仓外校验 SKIP 明示）", v19)

    # ---- 输出 ----
    passed = sum(1 for _, _, ok, _ in results if ok)
    for aid, name, ok, detail in results:
        print("[%s] %s %s" % ("OK" if ok else "FAIL", aid, name))
        if detail:
            print("       %s" % detail)
    print("-" * 64)
    print("RESULT: %d/%d PASS, RC=%d" % (passed, len(results), 0 if passed == len(results) else 1))
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--update-golden", action="store_true")
    a = ap.parse_args()
    sys.exit(main(a.update_golden))
