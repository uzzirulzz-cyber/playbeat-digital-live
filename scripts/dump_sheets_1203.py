#!/usr/bin/env python3
"""Dump the operational sheets of the master catalog for the daily cycle."""
import openpyxl

SRC = '/home/z/my-project/download/PlayBeat-Commercial-Catalog.xlsx'
OUT = '/home/z/my-project/scripts/sheets_dump_1203.txt'
SHEETS = ['Buyer Discovery & ICP', 'Outreach Playbook', 'USDT Payment Policy',
          'Sales Pipeline & CRM', 'Daily Ops & Report', 'Valuation & Pricing']

wb = openpyxl.load_workbook(SRC, data_only=True)
lines = []
for name in SHEETS:
    ws = wb[name]
    lines.append(f'===== SHEET: {name} ({ws.max_row} x {ws.max_column}) =====')
    for r in ws.iter_rows(values_only=True):
        vals = ['' if v is None else str(v).replace('\n', ' / ') for v in r]
        while vals and vals[-1] == '':
            vals.pop()
        if vals:
            lines.append(' | '.join(vals))
    lines.append('')

with open(OUT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))
print(f'wrote {OUT}, {len(lines)} lines')
