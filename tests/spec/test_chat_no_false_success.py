#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SPEC-007 断言：chat 成功态不得假成功（code=0 但空 reply）。

不变量：当 r.code===0 时，必须写入非空 reply；空 reply 必须走失败分支
（保留/清空 assistant 占位并报错），MUST NOT 退出 loading 后渲染空占位 '…'。
用源码级静态扫描：检查成功分支是否对 reply 做非空校验。
run() -> (bool, detail)；collect() 可被 monkeypatch 注入违规。
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FE = os.path.join(ROOT, 'miniprogram', 'pages', 'chat', 'chat.js')


def collect():
    with open(FE, encoding='utf-8') as f:
        return f.read()


def test_no_false_success():
    fe = collect()
    # 成功分支：从 `if (r.code === 0` 起取窗口（容忍 && 附加条件与嵌套 {}）
    m = re.search(r'if\s*\(\s*r\.code\s*===\s*0\b', fe)
    if not m:
        return False, 'success branch not found'
    block = fe[m.start():m.start() + 400]
    # 合法的非空判定写法（任一）：!reply / reply === '' / reply ? / reply.trim() / reply.length
    guard = re.search(
        r'!r\.reply|r\.reply\s*===\s*["\']{2}|r\.reply\s*\?'
        r'|r\.reply\.trim\(\)|r\.reply\.length|typeof\s+r\.reply', block)
    # r.reply || '' 不算 guard（它正是假成功写法）
    has_guard = bool(guard)
    if not has_guard:
        return False, 'success branch writes empty reply without guard (false success)'
    return True, 'success branch guards empty reply'


if __name__ == '__main__':
    ok, detail = test_chat_no_false_success()
    print('SPEC-007 %s %s' % ('PASS' if ok else 'FAIL', detail))
    sys.exit(0 if ok else 1)
