#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SPEC-005 断言：所有注册页必须可达。

不变量：app.json.pages 中每一页，要么是首页（pages[0]），
要么至少有一个 navigator url 指向它（来自任意 wxml）。
防「注册但不可达」假成功（DEF-004 的第二根因）。
run() -> (bool, detail)；collect() 可被 monkeypatch 注入违规。
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MINI = os.path.join(ROOT, 'miniprogram')


def collect():
    with open(os.path.join(MINI, 'app.json'), encoding='utf-8') as f:
        pages = json.load(f)['pages']
    linked = set()
    for dirpath, _dirs, names in os.walk(MINI):
        for name in names:
            if not name.endswith('.wxml'):
                continue
            with open(os.path.join(dirpath, name), encoding='utf-8') as f:
                text = re.sub(r'<!--.*?-->', '', f.read(), flags=re.S)
            for m in re.finditer(r'navigator[^>]*\burl\s*=\s*"([^"]+)"', text):
                u = m.group(1).lstrip('/')
                if u.endswith('.wxml'):
                    u = u[:-5]
                linked.add(u)
    return pages, linked


def test_all_pages_reachable():
    pages, linked = collect()
    unreachable = [p for p in pages if p != pages[0] and p not in linked]
    if unreachable:
        return False, 'unreachable pages: %s' % ', '.join(unreachable)
    return True, '%d pages all reachable (home=%s)' % (len(pages), pages[0])


if __name__ == '__main__':
    ok, detail = test_all_pages_reachable()
    print('SPEC-005 %s %s' % ('PASS' if ok else 'FAIL', detail))
    sys.exit(0 if ok else 1)
