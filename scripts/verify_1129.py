#!/usr/bin/env python3
"""2026-11-29 cycle verification: CRM integrity, drafts, README, report completeness."""
import csv, os, re

CRM = "/home/z/my-project/download/playbeat-sales-crm.csv"
DRAFTS = "/home/z/my-project/download/outreach-drafts"
REPORT = "/home/z/my-project/download/sales-reports/report-2026-11-29.md"
ok = True

def check(label, cond, detail=""):
    global ok
    print(("PASS " if cond else "FAIL ") + label + (f" — {detail}" if detail else ""))
    if not cond: ok = False

# 1. CRM
with open(CRM, newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
check("CRM row count = 57", len(rows) == 57, str(len(rows)))
check("CRM all 14 fields per row", all(len(r) == 14 and None not in r.values() for r in rows))
check("CRM statuses all Researched", all(r["status"] == "Researched" for r in rows),
      str({r["status"] for r in rows}))
ids = [r["leadId"] for r in rows]
check("CRM IDs sequential PB-L-0001..0057", ids == [f"PB-L-{i:04d}" for i in range(1, 58)])
newq = [r for r in rows if r["leadId"] in ("PB-L-0047","PB-L-0048","PB-L-0049","PB-L-0050","PB-L-0051")]
check("5 new qualified leads due 2026-11-30", all(r["nextFollowUp"] == "2026-11-30" for r in newq),
      "; ".join(f"{r['leadId']}={r['nextFollowUp']}" for r in newq))
r32 = next(r for r in rows if r["leadId"] == "PB-L-0032")
r13 = next(r for r in rows if r["leadId"] == "PB-L-0013")
check("PB-L-0032 re-scored to 70", r32["score"] == "70" and "RE-SCORE" in r32["notes"])
check("PB-L-0032 Trustpilot claim retired", "RETIRED" in r32["notes"])
check("PB-L-0013 re-scored to 67", r13["score"] == "67" and "RE-SCORE" in r13["notes"])
scores = [int(r["score"]) for r in rows]
check("all scores 0-100", all(0 <= s <= 100 for s in scores))
check("qualified = 25", sum(1 for s in scores if s >= 60) == 25)
tot = sum(int(r["expectedValueUsd"]) for r in rows)
qev = sum(int(r["expectedValueUsd"]) for r in rows if int(r["score"]) >= 60)
check("EV totals match report", (tot, qev) == (201690, 106640), f"${tot:,}/${qev:,}")

# 2. Drafts
today = sorted(f for f in os.listdir(DRAFTS) if f.startswith("2026-11-29_"))
check("3 new draft files exist", len(today) == 3, str(today))
for f in today:
    t = open(os.path.join(DRAFTS, f), encoding="utf-8").read()
    check(f"draft {f[:40]}… complete", len(t) > 1200 and "NOT SENT" in t
          and "Fact base" in t and "unsubscribe" in t and "[Owner name]" in t)
all_drafts = [f for f in os.listdir(DRAFTS) if f.endswith("first-touch.md")]
check("12 first-touch drafts total", len(all_drafts) == 12, str(len(all_drafts)))

# 3. README
rd = open(os.path.join(DRAFTS, "README.md"), encoding="utf-8").read()
check("README queue = 12 drafts", "12 drafts ready" in rd)
check("README lists PB-L-0047 CFE next", "PB-L-0047 CFE Marketing Services (66" in rd)
check("README no injected artifacts", "Review the changes" not in rd)

# 4. Report
rep = open(REPORT, encoding="utf-8").read()
missing = [str(i) for i in range(1, 21)
           if not re.search(rf"\|\s*{i}\s*\|", rep)]
check("report has all 20 numbered fields", not missing, "missing: " + ",".join(missing))
check("report date header", "**Date:** 2026-11-29" in rep)
check("report: revenue $0.00 stated", "$0.00" in rep)
check("report: targets line", "Targets: 3 sales / $1,000 — ACTUAL: 0 sales / $0.00 verified" in rep)
body = rep.split("| 20 |")[0]  # fields 1-19 only; field 20 legitimately plans future actions
check("report fields 1-19 claim no past stage changes",
      all(x not in body for x in ("log 'Contacted'", "'Interested'", "Payment confirmed", "stage: Contacted")))
check("report: no unexplained placeholders",
      not re.search(r"XXX|TODO|待补充|【", rep))
check("report traceability footer", "No leads, replies, sales or revenue were fabricated" in rep)

print("\nRESULT:", "ALL CHECKS PASSED" if ok else "FAILURES PRESENT")
