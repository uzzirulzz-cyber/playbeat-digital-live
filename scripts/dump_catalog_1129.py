#!/usr/bin/env python3
"""Dump PlayBeat Commercial Catalog sheets + CRM CSV state for the 2026-11-29 cycle."""
import openpyxl, csv, os, sys

CAT = "/home/z/my-project/download/PlayBeat-Commercial-Catalog.xlsx"
CRM = "/home/z/my-project/download/playbeat-sales-crm.csv"

wb = openpyxl.load_workbook(CAT, data_only=True)
print("=== CATALOG SHEETS ===")
print(wb.sheetnames)

for name in ["Outreach Playbook", "ICP", "Pipeline", "USDT", "Daily Ops"]:
    if name not in wb.sheetnames:
        alt = [s for s in wb.sheetnames if name.lower() in s.lower()]
        if alt:
            name = alt[0]
        else:
            print(f"\n!!! No sheet matching '{name}'")
            continue
    ws = wb[name]
    print(f"\n=== SHEET: {name} ({ws.max_row} rows x {ws.max_column} cols) ===")
    for r in ws.iter_rows(values_only=True):
        cells = [("" if c is None else str(c)) for c in r]
        if not any(cells):
            continue
        print(" | ".join(cells)[:600])

print("\n=== CRM CSV ===")
with open(CRM, newline="", encoding="utf-8") as f:
    rows = list(csv.reader(f))
print(f"rows(incl header): {len(rows)}")
print("HEADER:", rows[0])
stages = {}
due_today = []
TODAY = "2026-11-29"
for row in rows[1:]:
    if not row or not any(row):
        continue
    stages[row[0]] = stages.get(row[0], 0) + 1
    joined = ",".join(row)
    if TODAY in joined:
        due_today.append(row)
print("stage counts:", stages)
print(f"\nrows mentioning {TODAY}: {len(due_today)}")
for row in due_today:
    print("  DUE:", row)

# also show any rows with next follow-up dates around today
hdr = rows[0]
date_cols = [i for i, h in enumerate(hdr) if "follow" in h.lower() or "date" in h.lower()]
print("\ndate columns:", date_cols, [hdr[i] for i in date_cols])
nearby = []
for row in rows[1:]:
    for i in date_cols:
        if i < len(row) and row[i] and row[i] >= "2026-11-28" and row[i] <= "2026-12-02":
            nearby.append(row)
            break
print(f"rows with follow-up dates 2026-11-28..12-02: {len(nearby)}")
for row in nearby[:60]:
    print("  NEAR:", row[:12])
