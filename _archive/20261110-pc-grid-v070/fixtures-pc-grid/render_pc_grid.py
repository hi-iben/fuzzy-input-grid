#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pc-grid/1.0 机制壳 · 仓内测试夹具（派生物，非真值源）
======================================================
依 docs/design/pc-grid-contract.md 独立实现的最小等价渲染器，用于形态① 垂直切片。

与 ~/.workbuddy/skills/gficp-grid/render.py 对齐的四项通用机制：
  1. CLI: --data / --template / --output / --schema，另支持 stdin
  2. {{KEY}} 字符串替换
  3. 关键占位符漏填告警（不静默丢弃）
  4. 模板残留占位符扫描（忽略 HTML 注释）

与旧渲染器的差异（新契约要求）：
  - SCHEMA 由旧 38 键换为 pc-grid/1.0 的 12 键
  - 不继承 GRID_SIZE_CLASS 9/12 -> COL_4_VISIBLE 显隐规则
  - 新增 html.escape 转义（用户输入进 HTML 的注入防护）
  - 不注入当前时间，输出完全由 data + template 决定（保证确定性）

stdlib-only，零第三方依赖。
"""
import argparse
import html
import json
import pathlib
import re
import sys

SCHEMA = [
    "PCG_SCHEMA_VERSION",
    "PCG_TITLE",
    "PCG_UPDATED_AT",
] + ["PCG_CELL_%d" % i for i in range(1, 10)]

CONTRACT_VERSION = "pc-grid/1.0"
REQUIRED = tuple(SCHEMA)
PLACEHOLDER_RE = re.compile(r"\{\{([A-Z0-9_]+)\}\}")


def escape(value):
    return html.escape(str(value), quote=True)


def render(template_text, data):
    """返回 (html, warnings)；data 为已解析的 dict。"""
    if not isinstance(data, dict):
        raise ValueError("变量 JSON 顶层必须是对象")
    if data.get("schema_version") != CONTRACT_VERSION:
        raise ValueError("schema_version 必须为 %s" % CONTRACT_VERSION)
    if data.get("PCG_SCHEMA_VERSION") != CONTRACT_VERSION:
        raise ValueError("PCG_SCHEMA_VERSION 必须为 %s" % CONTRACT_VERSION)

    warnings = []
    missing = [k for k in REQUIRED if k not in data or str(data[k]).strip() == ""]
    if missing:
        warnings.append("关键占位符缺失或为空: %s" % ", ".join(missing))
    bad_type = [k for k in SCHEMA if k in data and not isinstance(data[k], str)]
    if bad_type:
        raise ValueError("以下键的值必须是 string: %s" % ", ".join(bad_type))

    out = template_text
    for key in SCHEMA:
        out = out.replace("{{%s}}" % key, escape(data.get(key, "")))

    no_comment = re.sub(r"<!--.*?-->", "", out, flags=re.DOTALL)
    left = sorted(set(PLACEHOLDER_RE.findall(no_comment)))
    if left:
        warnings.append("模板仍残留未替换占位符: %s" % ", ".join(left))
    return out, warnings


def main(argv=None):
    ap = argparse.ArgumentParser(description="pc-grid/1.0 占位符渲染器（测试夹具）")
    ap.add_argument("--template", default=None)
    ap.add_argument("--data", default=None)
    ap.add_argument("--output", default=None)
    ap.add_argument("--schema", action="store_true")
    args = ap.parse_args(argv)

    if args.schema:
        print("\n".join(SCHEMA))
        return 0
    if not args.output:
        print("[render] ERROR: 非 --schema 模式必须提供 --output", file=sys.stderr)
        return 2

    tpl = (pathlib.Path(args.template) if args.template
           else pathlib.Path(__file__).resolve().parent / "template.html")
    if not tpl.exists():
        print("[render] ERROR: 模板不存在: %s" % tpl, file=sys.stderr)
        return 2

    if args.data:
        raw = pathlib.Path(args.data).read_text(encoding="utf-8")
    elif not sys.stdin.isatty():
        raw = sys.stdin.read()
    else:
        print("[render] ERROR: 需 --data 或 stdin 提供变量 JSON", file=sys.stderr)
        return 2
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        print("[render] ERROR: 变量不是合法 JSON: %s" % e, file=sys.stderr)
        return 2

    try:
        result, warnings = render(tpl.read_text(encoding="utf-8"), data)
    except (ValueError, OSError) as e:
        print("[render] ERROR: %s" % e, file=sys.stderr)
        return 2

    for w in warnings:
        print("[render] WARN: %s" % w, file=sys.stderr)

    out = pathlib.Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(result, encoding="utf-8", newline="\n")
    print("[render] OK: %s (%d bytes)" % (out.as_posix(), len(result.encode("utf-8"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
