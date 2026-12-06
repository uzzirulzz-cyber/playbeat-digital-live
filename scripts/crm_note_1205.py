#!/usr/bin/env python3
"""Append AUTORESPONDER note to PB-L-0032 (Funded Trading Plus) — 2026-12-05 watch.

Classification: Auto-Submitted: auto-generated Freshdesk automation, NOT a human
reply. Rule (b): log in CRM notes only, no stage change, no reply sent.
"""
import csv

CSV_PATH = "/home/z/my-project/download/playbeat-sales-crm.csv"
LEAD_ID = "PB-L-0032"
NOTE = (
    " | AUTORESPONDER (NOT a reply) 2026-12-03 08:17 UTC: Freshdesk automation from "
    "info@fundedtradingplus.com in the dispatch-2 thread (In-Reply-To matches SENT "
    "<179592873894.2843.14073377736418198850@playbeat.digital>; Auto-Submitted: "
    "auto-generated; Message-ID @automation.freshdesk.com) — 'ticket auto-close within "
    "24 hours' boilerplate, zero human substance. First caught by the 2026-12-05 11:00 +08 "
    "watch run (intervening scheduled runs 12-03 19:00 through 12-05 03:00 left no WATCH "
    "LOG entries). Logged per autoresponder rule: NOT counted as a reply, stage stays "
    "Contacted, no response sent (auto-submitted mail is never replied to). Insight for "
    "follow-up 1: the first touch landed in FTP's Freshdesk support queue, so their "
    "ticket auto-closes without human eyes — a follow-up should re-enter via the same "
    "address or the CEO channel already on file (simon@fundedtradingplus.com)."
)

with open(CSV_PATH, encoding="utf-8-sig", newline="") as f:
    rows = list(csv.reader(f))

header, body = rows[0], rows[1:]
idx = {name.strip(): i for i, name in enumerate(header)}
lead_col, notes_col = idx["leadId"], idx["notes"]

hit = 0
for r in body:
    if r and r[lead_col].strip() == LEAD_ID:
        if NOTE in r[notes_col]:
            print("note already present — no change")
            hit += 1
            break
        r[notes_col] = (r[notes_col].rstrip() + NOTE)
        hit += 1
        break
assert hit == 1, f"expected exactly 1 row for {LEAD_ID}, touched {hit}"

with open(CSV_PATH, "w", encoding="utf-8-sig", newline="") as f:
    csv.writer(f, quoting=csv.QUOTE_MINIMAL).writerows([header] + body)

print(f"OK: AUTORESPONDER note appended to {LEAD_ID} (no stage/follow-up change)")
