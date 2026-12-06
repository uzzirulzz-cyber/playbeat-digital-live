#!/usr/bin/env python3
"""Fix Pipeline Starter sheet layout: move 14 appended lead rows to right after seed leads (row 6),
so seeds (3-6) -> new leads (7-20) -> directory channels section."""
import openpyxl

XLSX_PATH = "/home/z/my-project/download/PlayBeat-Commercial-Catalog.xlsx"
wb = openpyxl.load_workbook(XLSX_PATH)
ws = wb["Pipeline Starter"]

# 1) locate appended block: rows with col A starting 'PB-L-0005'..'PB-L-0018' at row > 7
appended = {}
for r in range(7, ws.max_row + 1):
    v = ws.cell(row=r, column=1).value
    if v and str(v).startswith("PB-L-"):
        appended[r] = [ws.cell(row=r, column=c).value for c in range(1, 15)]
print(f"Found {len(appended)} appended lead rows at rows {sorted(appended)}")

# capture values in lead order
vals = [appended[r] for r in sorted(appended)]
assert len(vals) == 14 and vals[0][0] == "PB-L-0005" and vals[13][0] == "PB-L-0018"

# 2) delete those rows (bottom-up to keep indices stable)
for r in sorted(appended, reverse=True):
    ws.delete_rows(r)

# 3) also delete now-empty trailing rows (formatting artifacts)
while ws.max_row > 1:
    row_vals = [ws.cell(row=ws.max_row, column=c).value for c in range(1, 16)]
    if all(v is None or str(v).strip() == "" for v in row_vals):
        ws.delete_rows(ws.max_row)
    else:
        break

# 4) verify seed rows 3-6 and directory section start
seed_check = [ws.cell(row=i, column=1).value for i in range(3, 7)]
print("Seed rows 3-6:", seed_check)
dir_row = 7
dir_label = ws.cell(row=dir_row, column=1).value
print(f"Row 7 currently: {dir_label}")

# 5) insert 14 rows at row 7 (before directory section) and fill
ws.insert_rows(7, 14)
for i, rowvals in enumerate(vals):
    for c, v in enumerate(rowvals, start=1):
        ws.cell(row=7 + i, column=c, value=v)

# 6) save + verify final layout
wb.save(XLSX_PATH)
wb2 = openpyxl.load_workbook(XLSX_PATH, data_only=True)
ws2 = wb2["Pipeline Starter"]
print(f"Total rows now: {ws2.max_row}")
for r in range(1, ws2.max_row + 1):
    a = ws2.cell(row=r, column=1).value
    b = ws2.cell(row=r, column=2).value
    print(f"  row {r}: {str(a)[:44] if a is not None else ''} | {str(b)[:36] if b is not None else ''}")
