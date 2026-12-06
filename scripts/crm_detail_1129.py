#!/usr/bin/env python3
"""Pull specific CRM rows + Commercial Catalog SKU details for 2026-11-29 cycle."""
import openpyxl, csv

CRM = "/home/z/my-project/download/playbeat-sales-crm.csv"
CAT = "/home/z/my-project/download/PlayBeat-Commercial-Catalog.xlsx"

with open(CRM, newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
print(f"CRM rows: {len(rows)}")
want = ["PB-L-0013", "PB-L-0016", "PB-L-0018", "PB-L-0032", "PB-L-0033", "PB-L-0045", "PB-L-0046"]
for r in rows:
    if r["leadId"] in want:
        print("\n---", r["leadId"], "---")
        for k, v in r.items():
            if v:
                print(f"  {k}: {v}")

# scores distribution + follow-up dates summary
from collections import Counter
scores = [int(r["score"]) for r in rows]
q = [r["leadId"] for r in rows if int(r["score"]) >= 60 and r["leadId"] not in
     ("PB-L-0001","PB-L-0002","PB-L-0003","PB-L-0005","PB-L-0009","PB-L-0012","PB-L-0019","PB-L-0020","PB-L-0023")]
print("\n=== Qualified (>=60) WITHOUT drafts ===")
for r in rows:
    if r["leadId"] in q:
        print(f"  {r['leadId']} {r['businessName']} score={r['score']} due={r['nextFollowUp']}")

dates = Counter(r["nextFollowUp"] for r in rows)
print("\nnextFollowUp distribution:", dict(sorted(dates.items())))

# Commercial Catalog sheet — service SKUs
wb = openpyxl.load_workbook(CAT, data_only=True)
ws = wb["Commercial Catalog"]
print(f"\n=== Commercial Catalog ({ws.max_row} rows) — B2B services ===")
for r in ws.iter_rows(values_only=True):
    cells = [("" if c is None else str(c)) for c in r]
    line = " | ".join(cells)
    if "PB-SVC" in line:
        print(line[:400])
