#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""yaml_lite.py — governance/*.yaml 的零依赖最小解析器。

只用标准库，解析本仓 specs.yaml／defects.yaml 的受限 YAML 子集：
  - 顶层 `- key: value` 列表（每项一个 dict）
  - 标量：str / bool / null / int
  - 块标量 `key: >` 后接更深缩进文本（折叠为一行）
  - `#` 整行注释
MUST NOT 当成通用 YAML 解析器；超出子集即抛错（fail-loud）。
"""


def _scalar(s):
    s = s.strip()
    if s == '' or s == 'null' or s == '~':
        return None
    if s == 'true':
        return True
    if s == 'false':
        return False
    if (s.startswith('"') and s.endswith('"')) or (s.startswith("'") and s.endswith("'")):
        return s[1:-1]
    try:
        return int(s)
    except ValueError:
        return s


def _indent(line):
    return len(line) - len(line.lstrip(' '))


def parse_list(path):
    """解析顶层为 list[dict] 的 YAML；返回 list。"""
    with open(path, encoding='utf-8') as f:
        lines = f.read().splitlines()

    items = []
    current = None
    block = None  # dict(key=..., indent=..., lines=[])

    def flush_block():
        nonlocal block
        if block is not None and current is not None:
            current[block['key']] = ' '.join(x.strip() for x in block['lines'] if x.strip())
        block = None

    for raw in lines:
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        ind = _indent(raw)

        if raw.lstrip().startswith('- '):
            flush_block()
            current = {}
            items.append(current)
            rest = raw.lstrip()[2:].strip()
            if ':' in rest:
                k, v = rest.split(':', 1)
                k, v = k.strip(), v.strip()
                if v in ('>', '|'):
                    block = {'key': k, 'indent': ind, 'lines': []}
                else:
                    current[k] = _scalar(v)
            continue

        # 块内容：缩进必须严格大于块键所在行缩进
        if block is not None and ind > block['indent']:
            block['lines'].append(raw)
            continue

        # 项内字段（缩进 <= 块键缩进，或块未激活）
        if ':' in line and current is not None:
            flush_block()
            k, v = line.split(':', 1)
            k, v = k.strip(), v.strip()
            if v in ('>', '|'):
                block = {'key': k, 'indent': ind, 'lines': []}
            else:
                current[k] = _scalar(v)
            continue

        raise ValueError('yaml_lite: unsupported line: %r' % raw)

    flush_block()
    return items
