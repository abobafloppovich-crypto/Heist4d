# -*- coding: utf-8 -*-
"""Проверка целостности контента heist3d.html: каждый предмет из пулов есть в LOOT_DB."""
import json
import re
import sys
from pathlib import Path

SRC = Path(sys.argv[1] if len(sys.argv) > 1 else 'heist3d.html').read_text(encoding='utf-8')


def parse_db(text):
    """Ключи LOOT_DB из всех Object.assign/литералов."""
    keys = set()
    for m in re.finditer(r"LOOT_DB(?:\s*=|\s*,)\s*\{", text):
        i = text.index('{', m.end() - 1)
        depth, j = 0, i
        while j < len(text):
            if text[j] == '{':
                depth += 1
            elif text[j] == '}':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        keys |= set(re.findall(r"'([^']+)'\s*:\s*\{\s*price", text[i:j]))
    return keys


def pools(text):
    out = {}
    for m in re.finditer(r"(?:const|var|let)\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*\[", text):
        name = m.group(1)
        i = text.index('[', m.end() - 1)
        depth, j = 0, i
        while j < len(text):
            if text[j] == '[':
                depth += 1
            elif text[j] == ']':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        body = text[i:j]
        items = re.findall(r"'([^']+)'", body)
        if items and (name.endswith('_POOL') or name.endswith('POOL') or name in (
                'CARGO', 'DIG_LOOT', 'APT_POOL', 'STASH', 'shopItems')) or name.startswith('SHOP_POOLS'):
            out[name] = items
    sm = re.search(r"SHOP_POOLS\s*=\s*\{", text)
    if sm:
        i = text.index('{', sm.end() - 1)
        depth, j = 0, i
        while j < len(text):
            if text[j] == '{':
                depth += 1
            elif text[j] == '}':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        for m in re.finditer(r"(\w+)\s*:\s*\[([^\]]*)\]", text[i:j]):
            out['SHOP:' + m.group(1)] = re.findall(r"'([^']+)'", m.group(2))
    return out


db = parse_db(SRC)
missing, checked = [], 0
for pname, items in pools(SRC).items():
    for it in items:
        checked += 1
        if it not in db:
            missing.append((pname, it))
extra_used = set(re.findall(r"addToBag\('([^']+)'\)", SRC)) | set(re.findall(r"item:\s*'([^']+)'", SRC))
GIVE_ONLY = {'Аптечка', 'Ящик патронов'}
missing2 = sorted(x for x in extra_used if x not in db and x not in GIVE_ONLY)
print('LOOT_DB записей: %d, ссылок в пулах: %d' % (len(db), checked))
if missing:
    print('НЕТ В БАЗЕ (пулы):')
    for p, i in missing:
        print('  %-18s %s' % (p, i))
if missing2:
    print('НЕТ В БАЗЕ (addToBag/interact):', ', '.join(missing2))
print('SHOP_POOLS типов:', len([k for k in pools(SRC) if k.startswith('SHOP:')]))
print('OK' if not missing and not missing2 else 'FAIL')
