#!/usr/bin/env python3
"""Extract the full Commercial Catalog sheet into clean JSON for the storefront build.
Prints a compact per-SKU summary line for quick review."""
import json
import openpyxl

SRC = '/home/z/my-project/download/PlayBeat-Commercial-Catalog.xlsx'
OUT = '/home/z/my-project/scripts/catalog_products.json'

wb = openpyxl.load_workbook(SRC, data_only=True)
ws = wb['Commercial Catalog']

rows = list(ws.iter_rows(values_only=True))
# Find the header row by locating a cell exactly equal to 'SKU' (sheet has a leading empty column)
hdr_idx = None
for i, r in enumerate(rows[:6]):
    cells = [str(c).strip() if c is not None else '' for c in r]
    if 'SKU' in cells:
        hdr_idx = i
        break
if hdr_idx is None:
    raise SystemExit('header row with SKU not found')
header = [str(h).strip() if h is not None else '' for h in rows[hdr_idx]]
sku_col = header.index('SKU')
products = []
for r in rows[hdr_idx + 1:]:
    vals = list(r)
    if len(vals) <= sku_col or vals[sku_col] in (None, ''):
        continue
    sku = str(vals[sku_col]).strip()
    if not sku or sku == 'SKU':
        continue
    p = {}
    for i, key in enumerate(header):
        if key and i < len(vals):
            p[key] = vals[i] if vals[i] is not None else ''
    products.append(p)

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(products, f, ensure_ascii=False, indent=1)

print(f'extracted {len(products)} products -> {OUT}')
print('KEYS:', list(products[0].keys()))
print()
for p in products:
    sku = p.get('SKU', '')
    name = p.get('Product', '')
    cat = p.get('Category', '')
    tier = p.get('Tier', '')
    listp = p.get('Storefront list USD', '')
    intl = p.get('Intl price USD', '')
    floor = p.get('Min acceptable USD', '')
    print(f'{sku} | {cat}/{tier} | list ${listp} | intl ${intl} | floor ${floor} | {name}')
