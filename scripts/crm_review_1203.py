#!/usr/bin/env python3
"""Morning review of playbeat-sales-crm.csv: structure, due follow-ups, last IDs."""
import csv
from datetime import date, datetime

P = '/home/z/my-project/download/playbeat-sales-crm.csv'
TODAY = date(2026, 12, 3)

with open(P, encoding='utf-8-sig') as f:
    rows = list(csv.DictReader(f))
    f.seek(0)
    header = next(csv.reader(f))

K = {k: k for k in header}
LID = header[0]  # first column carries a BOM in the raw file
print('COLUMNS:', header)
print('TOTAL LEADS:', len(rows))
stages = {}
for r in rows:
    stages[r.get('status', '')] = stages.get(r.get('status', ''), 0) + 1
print('STAGES:', stages)

ids = [r.get(LID, '') for r in rows if r.get(LID, '').startswith('PB-L-')]
print('LAST LEAD ID:', ids[-1] if ids else None)

def parse_d(s):
    s = (s or '').strip()
    if not s:
        return None
    for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y'):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None

print()
print('== FOLLOW-UPS DUE on or before', TODAY, '==')
for r in rows:
    d = parse_d(r.get('nextFollowUp'))
    if d and d <= TODAY:
        print(f"{r[LID]} | {r.get('businessName','')} | status={r.get('status','')} "
              f"| score={r.get('score','')} | due={d} | contact={r.get('contactChannel','')}")

print()
print('== ALL Qualified / Interested / above ==')
for r in rows:
    st = r.get('status', '')
    if st in ('Qualified', 'Interested', 'Proposal submitted', 'Negotiation', 'Payment pending',
              'Payment confirmed', 'Demonstration scheduled'):
        print(f"{r[LID]} | {r.get('businessName','')} | {st} | score={r.get('score','')} "
              f"| lastContacted={r.get('lastContacted','')} | next={r.get('nextFollowUp','')}")
