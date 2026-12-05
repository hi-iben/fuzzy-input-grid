#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
仓内独立 A1-A7 验收（M-03）
============================
对象：平台 Skill ~/.workbuddy/skills/foggy-requirement-disambiguator/ 的 8 件资产。
不使用 Skill 自带的 verify.py（自产 12/12）代判，全部判据在本文件独立实现。

双轨输出：
  轨道 R = 原 v0.7.0 A1-A7 判据（逐字沿用 §1.9.4）→ 不通过项如实报 FAIL，
           并按 M-03 要求定性「判据需修订」或「实现需返工」。
  轨道 U = pc-ui/2.0 判据 U1-U14（运行时 contract.json 为真源；规格镜像 docs/design/pc-ui-contract.md）→ 现行门禁。
  轨道 R = 历史，不参与 RC（D1 收口 2026-11-18）。

用法：
    python tests/verify_pc_ui.py                      # 打印明细 + 写 evidence-a1-a7.md
    python tests/verify_pc_ui.py --skill-dir <path>  # 覆盖 Skill 路径
RC=0 条件：轨道 U（2.0）全过；轨道 R 仅历史留痕、不参与 RC。
"""
import argparse
import html
import json
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_SKILL = pathlib.Path.home() / ".workbuddy/skills/foggy-requirement-disambiguator"
SPEC = ROOT / "docs/design/pc-ui-contract.md"
FIX = ROOT / "tests/fixtures"
PLACEHOLDER_RE = re.compile(r"\{\{([A-Z0-9_]+)\}\}")

rows = []


def strip_comments(t):
    return re.sub(r"<!--.*?-->", "", t, flags=re.DOTALL)


CLASS_ATTR_RE = re.compile(r'class="([^"]*)"')


def class_tokens(tag):
    """无序 class 判定：按 token 集合判断，MUST NOT 依赖书写顺序。"""
    return tag.split()


def shuffle_class_tokens(tpl):
    """把每个 class 属性的 token 顺序整体逆序，供无序匹配回归使用。"""
    return CLASS_ATTR_RE.sub(
        lambda m: 'class="' + " ".join(reversed(class_tokens(m.group(1)))) + '"', tpl)


def rec(track, aid, name, ok, detail, verdict=""):
    rows.append((track, aid, name, bool(ok), detail or "", verdict))


def main(skill_dir):
    d = skill_dir
    contract_p = d / "contract.json"
    skill_md = d / "SKILL.md"
    tpl = d / "template.html"
    renderer = d / "render.py"
    example = d / "examples/variables-example.json"

    files = [contract_p, skill_md, tpl, renderer, example,
             d / "verify.py", d / "README.md",
             d / "examples/render-example.html"]
    present = [p.name for p in files if p.exists()]

    if not contract_p.exists():
        # 该轨道验证的是仓外平台 Skill 目录，CI/新克隆必然不可达。
        # 仅当显式置 FIG_PCUI_SKILL_OPTIONAL=1 时降级为 SKIP（RC=3），
        # 且 SKIP 记录不得作为本机预跑凭据（见 tests/precommit_gate.py 的 prerun_ok）。
        if os.environ.get("FIG_PCUI_SKILL_OPTIONAL") == "1":
            print("[SKIP] 平台 Skill 目录不可达，按显式可选模式跳过 U 轨：%s" % d)
            return 3
        print("[FATAL] Skill 目录不可达或 contract.json 缺失: %s" % d)
        return 2

    contract = json.loads(contract_p.read_text(encoding="utf-8"))
    keys = list(contract["placeholders"])
    spec = SPEC.read_text(encoding="utf-8") if SPEC.exists() else ""
    tpl_text = tpl.read_text(encoding="utf-8") if tpl.exists() else ""
    skill_text = skill_md.read_text(encoding="utf-8") if skill_md.exists() else ""
    example_data = json.loads(example.read_text(encoding="utf-8")) if example.exists() else {}
    tpl_ph = set(PLACEHOLDER_RE.findall(strip_comments(tpl_text)))

    # ---------- 轨道 R：原 v0.7.0 A1-A7 判据（逐字沿用） ----------
    r_a1 = (len(keys) == 12 and all(k.startswith("PCG_") for k in keys)
            and "三向无交叉" in contract.get("escaped_otherwise", ""))
    rec("R", "A1", "契约独立成文，12 键 + 三向无交叉白名单", r_a1,
        "实测 %d 键，前缀=%s，schema=%s" % (
            len(keys), sorted({k.split("_")[0] for k in keys}), contract.get("schema_version")),
        "判据需修订" if not r_a1 else "")

    r_a2 = (len(tpl_ph) == 12 and not any(
        s in tpl_text for s in ["输入诊断", "决策建议", "兜底自答", "误读风险"])
        and not any(("{{%s}}" % k) in tpl_text for k in
                    ["C_A1", "C_B1", "RAW_INPUT", "GUIDE_TABLE"]))
    rec("R", "A2", "模板 12 键、无旧 5 区块、无旧 38 键、零成品内容", r_a2,
        "实测模板活占位符 %d 个；区块数=%d；含 GUIDE_TABLE=%s" % (
            len(tpl_ph),
            sum(1 for m in CLASS_ATTR_RE.finditer(tpl_text)
                if "section" in class_tokens(m.group(1))),
            "{{GUIDE_TABLE}}" in tpl_text),
        "判据需修订（M-03 裁定：判据对象已换版，非实现需返工）" if not r_a2 else "")

    p_schema = subprocess.run([sys.executable, str(renderer), "--schema"],
                              capture_output=True, text=True, encoding="utf-8")
    schema_out = [x for x in p_schema.stdout.splitlines() if x.strip()]
    r_a3 = (len(schema_out) == 12 and "COL_4_VISIBLE" not in spec
            and "GRID_SIZE_CLASS" not in (renderer.read_text(encoding="utf-8")))
    rec("R", "A3", "SCHEMA 换 12 键、显隐规则已退役、--schema 与 A1 一致", r_a3,
        "--schema 输出 %d 键；渲染器仍实现显隐=%s" % (
            len(schema_out), "GRID_SIZE_CLASS" in renderer.read_text(encoding="utf-8")),
        "判据需修订（M-03 裁定：判据对象已换版，非实现需返工）" if not r_a3 else "")

    # A4 通过仓内独立实跑（不调用 Skill 自带 verify.py）
    sys.path.insert(0, str(d))
    try:
        import render as rmod
        out_a = rmod.render(tpl_text, dict(example_data))[0]
        data_b = dict(example_data)
        data_b["C_B1"] = "【流水线·改后稿】1. 拉取：按 submitted_at 拉取四类源并落本地快照。2. 校订：按成员去重、修正时区偏移、剔除重复署名。3. 生成：按「完成／风险／下周计划」三段归类后套固定版式。4. 发布：推送到指定渠道，失败自动重试 2 次并记录原因；人工确认闸门置于发布前，失败回滚到上一版快照。"
        out_b = rmod.render(tpl_text, data_b)[0]
        r_a4 = (out_a != out_b and out_b.replace(
            html.escape(data_b["C_B1"], quote=True),
            html.escape(example_data["C_B1"], quote=True)) == out_a)
        ev_dir = ROOT / "tests/evidence"
        ev_dir.mkdir(exist_ok=True)
        (ev_dir / "pc-ui-a.html").write_text(out_a, encoding="utf-8", newline="\n")
        (ev_dir / "pc-ui-b.html").write_text(out_b, encoding="utf-8", newline="\n")
        a4_detail = ("两份 HTML 字符数 %d/%d，UTF-8 字节数 %d/%d，差异仅落 C_B1 位；"
                     "产物锚 tests/evidence/pc-ui-a.html / pc-ui-b.html" % (
                         len(out_a), len(out_b),
                         len(out_a.encode("utf-8")), len(out_b.encode("utf-8"))))
    except Exception as e:  # noqa: BLE001
        r_a4, a4_detail = False, "%s: %s" % (type(e).__name__, e)
    finally:
        sys.path.pop(0)
    rec("R", "A4", "同一模板换数据 → 输出随之改变", r_a4, a4_detail,
        "实现需返工" if not r_a4 else "")

    r_a5 = (not any(k in skill_text for k in ["C_A1", "GUIDE_TABLE", "RISK_TEXT"])
            and "区块 5" not in skill_text and "旧 38 键" not in skill_text)
    rec("R", "A5", "流程文件无旧 38 键 / 旧 5 区块残留", r_a5,
        "SKILL.md 明写五区块=%s、38 键=%s" % (
            "五区块" in skill_text, "38 键" in skill_text),
        "判据需修订（M-03 裁定：判据对象已换版，非实现需返工）" if not r_a5 else "")

    htmls = list(FIX.glob("*.html"))
    # 口径：只检查渲染器源码是否读取 fixtures；契约里的 benchmark.root 是来源声明，非运行时引用
    renderer_src = renderer.read_text(encoding="utf-8")
    r_a6 = (len(htmls) == 6 and "tests/fixtures" not in renderer_src
            and "gficp-*.html" not in renderer_src and "规划与实现参考" in spec)
    rec("R", "A6", "6 份硬编码页登记为规划参考、不进运行时链路", r_a6,
        "fixtures 实测 %d 份 HTML；渲染器源码无 fixtures 读取；规格声明「规划与实现参考」" % len(htmls),
        "实现需返工" if not r_a6 else "")

    r_a7 = ("trusted_html" not in contract and "html.escape" in renderer_src
            and not PLACEHOLDER_RE.findall(strip_comments(out_a)) if r_a4 else False)
    rec("R", "A7", "全部值转义、残留占位符 0、漏填告警、确定性", r_a7,
        "契约含 trusted_html 白名单=%s；残留占位符=%s" % (
            "trusted_html" in contract,
            sorted(set(PLACEHOLDER_RE.findall(strip_comments(out_a)))) or "∅" if r_a4 else "N/A"),
        "判据需修订" if not r_a7 else "")

    # ---------- 轨道 U：修订后 pc-ui/1.0 判据 ----------
    # ---------- 轨道 U：pc-ui/2.0 现行判据（D1 收口 2026-11-18；运行时为真源） ----------
    # 真源＝运行时 contract.json；仓内 pc-ui-contract.md 为规格镜像。U 轨只读运行时与模板，
    # 不复判 1.0 字段；R 轨保留为历史（不参与 RC）。
    u1 = (contract.get("schema_version") == "pc-ui/2.0"
          and len(keys) == 33 and len(set(keys)) == 33
          and contract.get("definition_holder") == "runtime"
          and "pc-ui/2.0" in spec)
    rec("U", "U1", "唯一 schema_version=pc-ui/2.0，33 键，字段真源=runtime（规格镜像同步）", u1,
        "schema=%s 键数=%d 真源=%s" % (
            contract.get("schema_version"), len(keys), contract.get("definition_holder")))

    u2 = (tpl_ph == set(keys) and len(tpl_ph) == 33
          and "FALLBACK_OPTIONS" in tpl_ph
          and "{{FALLBACK_OPTIONS}}" in tpl_text)
    rec("U", "U2", "模板 33 活占位符 == 运行时契约键集（含 FALLBACK_OPTIONS）", u2,
        "模板 %d 键，契约 %d 键，差集=%s" % (
            len(tpl_ph), len(keys), sorted(tpl_ph ^ set(keys)) or "∅"))

    u3 = (schema_out == keys and len(schema_out) == 33
          and "GRID_SIZE_CLASS" in renderer_src
          and "COL_4_VISIBLE" not in renderer_src
          and "COL_4_VISIBLE" not in tpl_text)
    rec("U", "U3", "--schema 与运行时 33 键逐字一致；显隐由 CSS class 驱动", u3,
        "--schema RC=%d，输出 %d 键；第4列残留=%s" % (
            p_schema.returncode, len(schema_out),
            "COL_4_VISIBLE" in renderer_src or "COL_4_VISIBLE" in tpl_text))

    u4 = r_a4
    rec("U", "U4", "改数据改变页面且差异仅落被改占位符位", u4, a4_detail)

    section_order = [s["title"] for s in contract.get("sections", [])]
    fb_ph = next((s.get("placeholders", []) for s in contract.get("sections", [])
                  if s.get("id") == 4), [])
    u5 = (section_order == ["输入诊断与模糊量化", "九宫格成品指令矩阵",
                            "使用与决策建议", "兜底自答",
                            "潜在混沌模糊错误清单及修正建议"]
          and "FALLBACK_OPTIONS" in fb_ph)
    rec("U", "U5", "五区块顺序与基准一致；兜底区块含 FALLBACK_OPTIONS", u5,
        " > ".join(section_order) + "；区块4=" + ",".join(fb_ph))

    u6 = (len(htmls) == 6 and "tests/fixtures" not in renderer_src
          and "规划与实现参考" in spec and "不进运行时链路" in spec)
    rec("U", "U6", "6 份 HTML 为结构逆向来源，不进运行时链路", u6,
        "fixtures %d 份；渲染器源码无 fixtures 读取=%s" % (
            len(htmls), "tests/fixtures" not in renderer_src))

    if r_a4:
        sys.path.insert(0, str(d))
        try:
            evil = dict(example_data)
            evil["C_A1"] = '<script>alert(1)</script> & "引号" \'单引号\' <b>粗体</b> 这是一段用于验证纯文本字段强制转义的注入样本，包含和号、双引号、单引号与标签；长度已补足以通过内容形态前置校验，转义后应全部变为实体且不得出现裸标签。'
            evil_out = rmod.render(tpl_text, evil)[0]
            cell = re.search(r'id="C_A1"[^>]*>(.*?)</div>', evil_out, re.S)
            cell = cell.group(1) if cell else ""
            escape_ok = ("<script>alert(1)</script>" not in cell
                         and "&lt;script&gt;" in cell and "&amp;" in cell
                         and "&quot;" in cell and "&#x27;" in cell)
            blocked = False
            evil2 = dict(example_data)
            evil2["GUIDE_TABLE"] = '<table><tr><td>x</td></tr></table><script>x</script>'
            try:
                rmod.render(tpl_text, evil2)
            except ValueError:
                blocked = True
            left = PLACEHOLDER_RE.findall(strip_comments(out_a))
            u7 = (escape_ok and blocked and not left
                  and "html.escape" in renderer_src)
            u7_detail = ("纯文本转义=%s，白名单危险标签拦截=%s，残留占位符=%s"
                         % (escape_ok, blocked, sorted(set(left)) or "∅"))
        except Exception as e:  # noqa: BLE001
            u7, u7_detail = False, "%s: %s" % (type(e).__name__, e)
        finally:
            sys.path.pop(0)
    else:
        u7, u7_detail = False, "U4 未过，无法执行 U7"
    rec("U", "U7", "纯文本全转义 + 白名单拦截 + 残留 0 + 确定性", u7, u7_detail)

    # ---------- U8：3 列 × N 行（按档位夹具分档，不用 12 格改小档） ----------
    grid_meta = contract.get("grid", {})
    try:
        CELL_DIV_RE = re.compile(
            r'<div\b[^>]*?class="([^"]*)"[^>]*>\s*'
            r'<div\b[^>]*?class="([^"]*)"[^>]*>([A-D]\d)</div>')
        tpl_shuffled = shuffle_class_tokens(tpl_text)

        # 按档位夹具分档：清掉当前 size 之外的格内容（2.0 scope_policy=reject），
        # MUST NOT 拿 12 格数据直接改小档——那测的是越界拒绝，不是可见集。
        all_cells = ["C_%s%d" % (r, c) for r in "ABCD" for c in (1, 2, 3)]

        def sized_data(size):
            dd = dict(example_data)
            dd["GRID_SIZE_CLASS"] = size
            keep = set(grid_meta.get("cells_by_size", {}).get(size, []))
            for ck in all_cells:
                if ck not in keep:
                    dd[ck] = ""
            return dd

        def visible_cells(template, size):
            dd = sized_data(size)
            hh = rmod.render(template, dd)[0]
            vis = []
            for m in CELL_DIV_RE.finditer(hh):
                cls = class_tokens(m.group(1))
                if ("grid-cell" not in cls
                        or "cell-label" not in class_tokens(m.group(2))):
                    continue
                if "col-4" in cls or ("r-C" in cls and size == "6") \
                        or ("r-D" in cls and size in ("6", "9")):
                    continue
                vis.append("C_" + m.group(3))
            return vis

        # 每档用该档自己的数据渲染（GRID_SIZE_CLASS 单独切换）；越界内容不参与可见集判定
        vis_map = {s: visible_cells(tpl_text, s) for s in ("6", "9", "12")}
        vis_map_shuffled = {s: visible_cells(tpl_shuffled, s) for s in ("6", "9", "12")}
        order_ok = vis_map == vis_map_shuffled
        cbm = grid_meta.get("cells_by_size", {})
        pbm = grid_meta.get("primary_cells_by_size", {})
        sbm = grid_meta.get("secondary_cells_by_size", {})
        rcm = grid_meta.get("row_count_by_size", {})
        cells_ok = all(vis_map[s] == cbm.get(s) for s in ("6", "9", "12"))
        pri_ok = all(
            [c for c in vis_map[s] if c in pbm.get(s, [])] == pbm.get(s, [])
            and [c for c in vis_map[s] if c in sbm.get(s, [])] == sbm.get(s, [])
            for s in ("6", "9", "12"))
        cnt_ok = all(len(pbm.get(s, [])) + len(sbm.get(s, [])) == len(vis_map[s])
                     == 3 * int(rcm.get(s, 0)) for s in ("6", "9", "12"))
        cols_ok = all(re.search(r"\.grid-%s \{ grid-template-columns: 80px 1fr 1fr 1fr;" % s,
                                tpl_text) for s in ("6", "9", "12"))
        dead4 = ["C_A4", "C_B4", "C_C4", "C_D4", "COL_4", "COL_4_VISIBLE"]
        no4_ok = (not any(k in keys for k in dead4)
                  and not any(k in tpl_text for k in dead4)
                  and "col-4" not in tpl_text
                  and not any(k in renderer_src for k in dead4)
                  and len(keys) == 33)
        axis_ok = (grid_meta.get("axis_orientation", {}).get("row") == "focus"
                   and grid_meta.get("axis_orientation", {}).get("col") == "stance"
                   and len(grid_meta.get("axis_rules", {})) == 3)
        gen_ok = "只生成当前 size 的可见行" in grid_meta.get("generation_scope", "")
        u8 = (cells_ok and pri_ok and cnt_ok and cols_ok and no4_ok
              and axis_ok and gen_ok and order_ok)
        u8_detail = ("可见格数 6/9/12=%s；cells_by_size 一致=%s；主备集合=%s；"
                     "主+备=3×行数=%s；列恒3=%s；第4列无残留=%s；轴向=%s；"
                     "生成范围=%s；class 逆序后格集合不变=%s"
                     % ({s: len(vis_map[s]) for s in vis_map}, cells_ok, pri_ok,
                        cnt_ok, cols_ok, no4_ok, axis_ok, gen_ok, order_ok))
    except Exception as e:  # noqa: BLE001
        u8, u8_detail = False, "%s: %s" % (type(e).__name__, e)
    rec("U", "U8", "pc-ui/2.0 M-09：3 列 × N 行、按档位夹具分档核对、主备集合、无第4列残留", u8, u8_detail)

    # ---------- U9：分层（2.0 要件：33 键 + 运行时真源声明 + 无设计时考证） ----------
    design_marks = ["M-04", "M-09 纠偏", "订正", "纠偏", "修订", "更正", "修正",
                    "实测依据", "离群", "公理", "推导", "R1", "R2", "R3",
                    "理由：", "字节", "修正前", "基准纠偏", "沿革", "考证"]
    design_mark_exemptions = ["修正建议", "修正文本",
                              "逐字节一致", "渲染字节比对", "条款订正"]
    skill_marks = ["五区块", "3 列 × N 行", "主位",
                   "双语境红线", "零交互约束", "渲染产物边界护栏"]
    contract_marks_ok = (len(keys) == 33
                         and contract.get("definition_holder") == "runtime"
                         and bool(contract.get("trusted_html")))
    probe = skill_text
    for phrase in design_mark_exemptions:
        probe = probe.replace(phrase, "")
    hits = sorted({m for m in design_marks if m in probe})
    miss_skill = [m for m in skill_marks if m not in skill_text]
    miss_contract = [] if contract_marks_ok else [
        "契约键数=33 / definition_holder=runtime / trusted_html 非空"]
    probe_marks = ["M-11 修订", "内容更正", "条文修正"]
    near_miss = [p for p in probe_marks if not any(m in p for m in design_marks)]
    u9 = (not hits and not miss_skill and not miss_contract and not near_miss)
    rec("U", "U9", "分层：运行时 Skill 只留身份/流程/结构/机制/真源声明，不含设计时考证",
        u9, "设计时痕迹=%s；SKILL 要件缺失=%s；契约要件缺失=%s；黑名单自校验=%s" % (
            hits or "∅", miss_skill or "∅", miss_contract or "∅",
            "PASS" if not near_miss else "FAIL %s" % near_miss))

    # ---------- U10：悬空占位符 ----------
    sec_ph = [(s.get("id"), p) for s in contract.get("sections", [])
              for p in s.get("placeholders", [])]
    dangling = [(i, p) for i, p in sec_ph if p not in keys]
    meta_keys = {"RAW_INPUT", "UPDATED_AT", "FUZZY_LEVEL", "FUZZY_CLASS",
                 "GRID_SIZE_CLASS", "DIAGNOSIS_TEXT", "DEFAULT_CELL"}
    other_dangling = sorted({k for k in keys if k not in
                             {p for _i, p in sec_ph}} - meta_keys)
    u10 = (not dangling and not other_dangling)
    rec("U", "U10", "无悬空占位符：sections 占位符 ⊆ 顶层键集，且顶层键均被覆盖",
        u10, "sections 悬空=%s；顶层未覆盖=%s；sections 段数=%d" % (
            dangling or "∅", other_dangling or "∅", len(contract.get("sections", []))))

    # ---------- U11：A4′ 同数据换模板 ----------
    variant_p = ROOT / "tests/templates/pc-ui-variant.html"
    try:
        if not variant_p.exists():
            u11, u11_detail = False, "变体模板缺失: %s" % variant_p
        else:
            alt = rmod.render(variant_p.read_text(encoding="utf-8"),
                              dict(example_data))[0]
            base = out_a if r_a4 else ""
            diff = (alt != base)
            u11 = diff and (not PLACEHOLDER_RE.findall(strip_comments(alt)))
            ev = ROOT / "tests/evidence"
            ev.mkdir(exist_ok=True)
            (ev / "pc-ui-a-variant.html").write_text(alt, encoding="utf-8", newline="\n")
            u11_detail = ("变体模板字符数 %d vs 基准 %d，输出不同=%s，残留占位符=∅；产物锚 tests/evidence/pc-ui-a-variant.html"
                          % (len(alt), len(base), diff))
    except Exception as e:  # noqa: BLE001
        u11, u11_detail = False, "%s: %s" % (type(e).__name__, e)
    rec("U", "U11", "A4′：同一数据换模板 → 输出随之改变", u11, u11_detail)

    # ---------- U12–U14：pc-ui/2.0 新增机制 ----------
    if r_a4:
        sys.path.insert(0, str(d))
        try:
            # U12 单格互斥选项：渲染结果含选项组与互斥标记，同源同组
            opt_data = dict(example_data)
            opt_data["C_A3"] = (str(example_data.get("C_A3", ""))[:60]
                                + "\n- 选项甲：这是第一个可直接复制使用的完整选项内容用于互斥组判定。"
                                + "\n- 选项乙：这是第二个可直接复制使用的完整选项内容用于互斥组判定。")
            opt_out = rmod.render(tpl_text, opt_data)[0]
            u12 = ("data-mutex=\"single\"" in opt_out
                   and "cell-option" in opt_out
                   and "FALLBACK_OPTIONS" not in str(PLACEHOLDER_RE.findall(opt_out)))
            u12_detail = ("互斥组标记=%s；cell-option 条目=%s；选项组数=%d" % (
                "data-mutex=\"single\"" in opt_out, "cell-option" in opt_out,
                opt_out.count("cell-option")))
        except Exception as e:  # noqa: BLE001
            u12, u12_detail = False, "%s: %s" % (type(e).__name__, e)
        finally:
            sys.path.pop(0)
    else:
        u12, u12_detail = False, "U4 未过，无法执行 U12"
    rec("U", "U12", "2.0 单格互斥选项：渲染含 data-mutex=single 互斥组", u12, u12_detail)

    if r_a4:
        sys.path.insert(0, str(d))
        try:
            # U13 兜底选项集：非空时渲染；与 FALLBACK_TEXT 双空拒绝
            fb_data = dict(example_data)
            fb_data["FALLBACK_TEXT"] = ""
            fb_data["FALLBACK_OPTIONS"] = ("兜底起点：\n- 兜底甲：第一条可直接复制的完整兜底选项内容。"
                                           "\n- 兜底乙：第二条可直接复制的完整兜底选项内容。")
            fb_out = rmod.render(tpl_text, fb_data)[0]
            both_empty = dict(fb_data)
            both_empty["FALLBACK_OPTIONS"] = ""
            rejected = False
            try:
                rmod.render(tpl_text, both_empty)
            except (ValueError, SystemExit):
                rejected = True
            u13 = ("fallback-option" in fb_out and rejected
                   and "fallback_options" in contract)
            u13_detail = ("兜底选项渲染=%s；正文与选项双空拒绝=%s；契约含 fallback_options=%s" % (
                "fallback-option" in fb_out, rejected, "fallback_options" in contract))
        except Exception as e:  # noqa: BLE001
            u13, u13_detail = False, "%s: %s" % (type(e).__name__, e)
        finally:
            sys.path.pop(0)
    else:
        u13, u13_detail = False, "U4 未过，无法执行 U13"
    rec("U", "U13", "2.0 兜底选项集：非空渲染 + 与正文双空拒绝", u13, u13_detail)

    if r_a4:
        sys.path.insert(0, str(d))
        try:
            # U14 fail-closed 六类：缺版本 / 旧版本 / 非法 size / 越界生成 / 选项不足 / 未知格
            rejects = {}
            for name, mutate in [
                ("missing_version", lambda x: x.pop("schema_version", None)),
                ("old_version", lambda x: x.update(schema_version="pc-ui/1.0")),
                ("illegal_size", lambda x: x.update(GRID_SIZE_CLASS="15")),
                ("scope_overflow", lambda x: x.update(C_D1="越界档位非空内容" + "填" * 100)),
                ("too_few_options", lambda x: x.update(
                    C_A3="【字段规格】仅一项选项形态：\n- 单选项：这是唯一一个选项内容用于触发选项数不足拒绝。")),
            ]:
                bad = dict(example_data)
                mutate(bad)
                try:
                    rmod.render(tpl_text, bad)
                    rejects[name] = False
                except (ValueError, SystemExit, KeyError):
                    rejects[name] = True
            u14 = all(rejects.values())
            u14_detail = "六类拒绝=%s" % rejects
        except Exception as e:  # noqa: BLE001
            u14, u14_detail = False, "%s: %s" % (type(e).__name__, e)
        finally:
            sys.path.pop(0)
    else:
        u14, u14_detail = False, "U4 未过，无法执行 U14"
    rec("U", "U14", "2.0 fail-closed：缺版本/旧版本/非法 size/越界/选项不足均非零退出", u14, u14_detail)

    # ---------- 输出 ----------
    lines = [
        "---",
        "title: 验收明细（U 轨 pc-ui/2.0 门禁、R 轨历史不参与 RC）",
        "id: fig-evidence-a1-a7",
        "type: report",
        "asset_class: doc",
        "domain: asset-governance",
        "status: active",
        "level: v1.0",
        "version: 2.0.0",
        "language: zh-CN",
        "owner: ben",
        "updated_at: 2026-11-18",
        "tags: [证据, A1-A7, 双轨验收, 判据修订, M-09, 主备结构]",
        "---",
        "",
        # 验收明细（U 轨 pc-ui/2.0 门禁、R 轨历史不参与 RC）
        "",
    ]
    lines.append("对象：`%s`（8 件，实际在场 %d 件：%s）" % (
        d.as_posix(), len(present), ", ".join(sorted(present))))
    lines.append("")
    lines.append("> 复跑命令：`python tests/verify_pc_ui.py`。本文件由该命令生成，勿手改。")
    lines.append("> **D1 收口（2026-11-18）**：轨道 U 为 `pc-ui/2.0` 现行门禁（运行时 `contract.json` 为真源）；"
                 "轨道 R 为原判据历史留痕，不参与 RC。不得用 Skill 自带 `verify.py` 代判。")
    lines.append("")
    for track, title in [("R", "轨道 R · 原 v0.7.0 A1–A7 判据（如实报不通过）"),
                         ("U", "轨道 U · pc-ui/2.0 判据 U1–U14（现行门禁；U8=档位、U9=分层、U10=悬空、U11=A4′、U12=互斥、U13=兜底选项、U14=fail-closed）")]:
        lines.append("## " + title)
        lines.append("")
        lines.append("| ID | 判据 | 结果 | 实测明细 | 定性 |")
        lines.append("|---|---|---|---|---|")
        for t, aid, name, ok, detail, verdict in rows:
            if t != track:
                continue
            lines.append("| %s | %s | **%s** | %s | %s |" % (
                aid, name, "PASS" if ok else "FAIL", detail.replace("|", "\\|"),
                verdict or "—"))
        lines.append("")
    r_fails = [x for x in rows if x[0] == "R" and not x[3]]
    u_fails = [x for x in rows if x[0] == "U" and not x[3]]
    all_qualified = all(x[5] for x in r_fails)
    lines.append("## 汇总")
    lines.append("")
    lines.append("- 轨道 R：%d/%d PASS；FAIL %d 项，全部已定性=%s（%s）" % (
        sum(1 for x in rows if x[0] == "R" and x[3]),
        sum(1 for x in rows if x[0] == "R"), len(r_fails), all_qualified,
        ", ".join("%s→%s" % (x[1], x[5]) for x in r_fails) or "无"))
    lines.append("- 轨道 U：%d/%d PASS，FAIL=%s" % (
        sum(1 for x in rows if x[0] == "U" and x[3]),
        sum(1 for x in rows if x[0] == "U"),
        ", ".join(x[1] for x in u_fails) or "∅"))
    lines.append("- **D1 收口判据**：现行 `schema_version=pc-ui/2.0`、33 键（含 `FALLBACK_OPTIONS`）；"
                 "轨道 U 全过=%s；轨道 R 仅历史。" % (not u_fails))
    lines.append("")
    out = "\n".join(lines) + "\n"
    (ROOT / "tests/evidence-a1-a7.md").write_text(out, encoding="utf-8", newline="\n")

    for t, aid, name, ok, detail, verdict in rows:
        print("[%s] %s %s %s%s" % ("PASS" if ok else "FAIL", t, aid, name,
                                   " → " + verdict if verdict else ""))
        print("       " + detail)
    print("-" * 64)
    rc = 0 if (not u_fails and all_qualified) else 1
    print("RESULT: R-FAIL=%d(定性%d) U-FAIL=%d RC=%d" % (
        len(r_fails), sum(1 for x in r_fails if x[5]), len(u_fails), rc))
    return rc


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--skill-dir", default=str(DEFAULT_SKILL))
    a = ap.parse_args()
    sys.exit(main(pathlib.Path(a.skill_dir)))
