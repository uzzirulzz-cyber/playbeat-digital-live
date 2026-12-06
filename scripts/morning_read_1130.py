#!/usr/bin/env python3
"""MORNING phase, cycle 2026-11-30 (executed 2026-12-01 00:00 +08).
Dump the catalog sheets needed this cycle (ICP scorecard, Outreach Playbook,
Daily Ops 20-field format, Pipeline, USDT) to a review file, and summarize the
CRM (statuses, follow-ups due, undrafted leads by score)."""
import json
from openpyxl import load_workbook

CAT = "/home/z/my-project/download/PlayBeat-Commercial-Catalog.xlsx"
OUT = "/home/z/my-project/scripts/catalog_review_1130.txt"

wb = load_workbook(CAT, data_only=True)
print("sheets:", wb.sheetnames)

lines = []
for name in wb.sheetnames:
    ws = wb[name]
    lines.append(f"\n{'='*80}\nSHEET: {name}  ({ws.max_row} rows x {ws.max_column} cols)\n{'='*80}")
    # ICP / Playbook / Daily Ops / Pipeline / USDT get full dumps; big product sheets trimmed
    full = name in ("ICP", "Outreach Playbook", "Daily Ops", "Pipeline", "USDT", "ICP Scorecard")
    max_r = ws.max_row if full else min(ws.max_row, 40)
    for r in range(1, max_r + 1):
        vals = []
        for c in range(1, ws.max_column + 1):
            v = ws.cell(row=r, column=c).value
            if v is None:
                continue
            s = str(v).replace("\n", " \\n ")
            if len(s) > 400:
                s = s[:400] + "…"
            vals.append(f"[c{c}] {s}")
        if vals:
            lines.append(f"r{r}: " + " | ".join(vals))

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print(f"wrote {OUT} ({len(lines)} lines)")

# --- CRM summary ---
import csv
CRM = "/home/z/my-project/download/playbeat-sales-crm.csv"
with open(CRM, newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
print(f"\nCRM rows: {len(rows)}")
from collections import Counter
print("status:", dict(Counter(r["status"] for r in rows)))
print("nextFollowUp <= 2026-12-02:")
for r in sorted(rows, key=lambda x: x["nextFollowUp"]):
    if r["nextFollowUp"] and r["nextFollowUp"] <= "2026-12-02":
        print(f'  {r["leadId"]} {r["businessName"][:38]:38} score={r["score"]:>3} {r["status"]:10} due={r["nextFollowUp"]} sku={r["productOfInterest"]}')
print("\nleads due 2026-11-30 or earlier, WITHOUT a draft file:")
import os
DR = "/home/z/my-project/download/outreach-drafts"
drafts = os.listdir(DR)
for r in rows:
    due = r["nextFollowUp"]
    if due and due <= "2026-11-30":
        has = any(r["leadId"] in d for d in drafts)
        print(f'  {r["leadId"]} {r["businessName"][:38]:38} score={r["score"]:>3} {r["status"]:10} due={due} draft={"YES" if has else "NO"}')
