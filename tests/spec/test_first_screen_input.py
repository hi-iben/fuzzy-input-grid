#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SPEC-004 断言：首屏必须可输入。

不变量：app.json.pages[0] 解析到的页面 wxml 含 textarea 或 input 可编辑控件。
run() -> (bool, detail)；first_page()/wxml_of() 可被 monkeypatch 注入违规。
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def first_page():
    with open(os.path.join(ROOT, 'miniprogram', 'app.json'), encoding='utf-8') as f:
        return json.load(f)['pages'][0]


def wxml_of(page):
    return os.path.join(ROOT, 'miniprogram', (page + '.wxml'))


def test_first_screen_editable():
    page = first_page()
    path = wxml_of(page)
    if not os.path.isfile(path):
        return False, 'first page wxml missing: %s' % page
    with open(path, encoding='utf-8') as f:
        text = f.read()
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    editable = bool(re.search(r'<(textarea|input)\b', text))
    has_submit = 'bindtap="onSubmit"' in text or 'bindtap="onSend"' in text
    if not editable:
        return False, 'first page %s has no editable control' % page
    if not has_submit:
        return False, 'first page %s has no submit entry' % page
    return True, 'first page=%s editable+submit present' % page


if __name__ == '__main__':
    ok, detail = test_first_screen_editable()
    print('SPEC-004 %s %s' % ('PASS' if ok else 'FAIL', detail))
    sys.exit(0 if ok else 1)
