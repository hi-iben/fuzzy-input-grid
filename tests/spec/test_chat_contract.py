#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SPEC-006 断言：chat 云端返回契约与前端消费字段一致（接口契约类）。

不变量：云函数成功返回必须含 reply 字段、失败返回必须含 error.code/error.message；
前端只消费这些字段，不得读不存在的字段（形状漂移即静默失败）。
用源码级静态扫描实现，不依赖真实 AI 调用。
run() -> (bool, detail)；collect() 可被 monkeypatch 注入违规。
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CF = os.path.join(ROOT, 'miniprogram', 'cloudfunctions', 'chat', 'index.js')
FE = os.path.join(ROOT, 'miniprogram', 'pages', 'chat', 'chat.js')


def collect():
    with open(CF, encoding='utf-8') as f:
        cf = f.read()
    with open(FE, encoding='utf-8') as f:
        fe = f.read()
    return cf, fe


def test_chat_contract():
    cf, fe = collect()
    fails = []
    # 云端成功契约：code=0 + reply
    if not re.search(r'code:\s*0', cf) or 'reply' not in cf:
        fails.append('cloud success lacks code:0/reply')
    # 云端失败契约：error.code + error.message
    if not re.search(r'error:\s*\{[^}]*code', cf, re.S) or 'message' not in cf:
        fails.append('cloud error lacks error.code/message')
    # 前端消费字段必须在云端契约中存在
    if 'r.reply' in fe and 'reply' not in cf:
        fails.append('frontend reads reply not produced by cloud')
    if 'r.error' in fe and 'error' not in cf:
        fails.append('frontend reads error not produced by cloud')
    if fails:
        return False, '; '.join(fails)
    return True, 'cloud fields {code,reply,error} match frontend consumption'


if __name__ == '__main__':
    ok, detail = test_chat_contract()
    print('SPEC-006 %s %s' % ('PASS' if ok else 'FAIL', detail))
    sys.exit(0 if ok else 1)
