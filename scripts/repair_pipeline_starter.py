#!/usr/bin/env python3
"""Repair Pipeline Starter sheet to original structure:
row2 title | row4 header | rows5-8 seeds 0001-0004 | new leads rows9-22 | directory section after.
Data lives in columns 2-15 (col B = Lead ID ... col O = Notes)."""
import openpyxl

XLSX_PATH = "/home/z/my-project/download/PlayBeat-Commercial-Catalog.xlsx"
wb = openpyxl.load_workbook(XLSX_PATH)
ws = wb["Pipeline Starter"]

# --- capture current state ---
new_leads = []   # my 14 rows currently at rows 7-20 (cols 1-14)
for r in range(7, 21):
    row = [ws.cell(row=r, column=c).value for c in range(1, 15)]
    if row[0] and str(row[0]).startswith("PB-L-"):
        new_leads.append(row)
assert len(new_leads) == 14 and new_leads[0][0] == "PB-L-0005" and new_leads[-1][0] == "PB-L-0018", new_leads[:2]

seed3 = [ws.cell(row=21, column=c).value for c in range(2, 16)]  # PB-L-0003
seed4 = [ws.cell(row=22, column=c).value for c in range(2, 16)]  # PB-L-0004
assert seed3[0] == "PB-L-0003" and seed4[0] == "PB-L-0004", (seed3[0], seed4[0])

# --- rebuild: delete everything from row 5 down, re-lay rows ---
# capture directory section (rows 24-31 currently: label, header, 4 channels, note)
dir_rows = []
for r in range(24, 32):
    dir_rows.append([ws.cell(row=r, column=c).value for c in range(2, 16)])
# row23 empty captured implicitly

ws.delete_rows(5, ws.max_row - 4)  # clear rows 5..end

rows_out = []
rows_out.append(["PB-L-0001"] + [None])  # placeholder, filled below
# rebuild seed rows 1-2 from live sheet? seeds 0001/0002 currently at rows 5-6 cols 2-15:
seed1 = None; seed2 = None
# capture BEFORE delete? too late. Re-read from a fresh copy? Simpler: hard-restore from CSV (source of truth)
import csv
with open("/home/z/my-project/download/playbeat-sales-crm.csv", "r", encoding="utf-8-sig", newline="") as f:
    crm = list(csv.reader(f))
hdr = crm[0]
def find(lid):
    for r in crm[1:]:
        if r and r[0] == lid:
            return r
    raise SystemExit(f"missing {lid} in CSV")
# CSV col order: leadId,businessName,industry,country,website,contactChannel,decisionMaker,
#               productOfInterest,score,status,lastContacted,nextFollowUp,expectedValueUsd,notes
# Sheet col order (cols 2-15): Lead ID, Company, Industry, Country, Website, Contact channel,
#               Decision-maker (public), Product of interest, Score, Stage, Last contact, Next follow-up,
#               Expected value USD, Notes / source
def csv_to_sheet(r):
    return [r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], int(r[8]), r[9], r[10], r[11], int(r[12]) if r[12] else None, r[13]]

order = ["PB-L-0001", "PB-L-0002", "PB-L-0003", "PB-L-0004"] + [row[0] for row in new_leads]
# sanity: CSV must contain exactly these 18 leads
assert len(crm) - 1 == 18

out_rows = [csv_to_sheet(find(lid)) for lid in order]
assert len(out_rows) == 18

# write: row4 header stays, rows 5-22 data (cols 2-15)
r = 5
for rowvals in out_rows:
    for c, v in enumerate(rowvals, start=2):
        ws.cell(row=r, column=c, value=v)
    r += 1
# row 23 blank, then directory section rows 24-31 (cols 2-15)
r = 24
for drow in dir_rows:
    for c, v in enumerate(drow, start=2):
        if v is not None:
            ws.cell(row=r, column=c, value=v)
    r += 1

wb.save(XLSX_PATH)

# --- verify ---
wb2 = openpyxl.load_workbook(XLSX_PATH, data_only=True)
ws2 = wb2["Pipeline Starter"]
print(f"max_row={ws2.max_row}")
for rr in range(1, ws2.max_row + 1):
    b = ws2.cell(row=rr, column=2).value
    c = ws2.cell(row=rr, column=3).value
    j = ws2.cell(row=rr, column=10).value  # Score col (2=ID,3=Company,4=Ind,5=Country,6=Site,7=Contact,8=DM,9=SKU,10=Score,11=Stage)
    print(f"  row {rr}: B={str(b)[:40] if b else ''} | C={str(c)[:32] if c else ''} | J(score)={j if j is not None else ''}")
