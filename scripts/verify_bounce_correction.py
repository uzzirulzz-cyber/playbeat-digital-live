#!/usr/bin/env python3
"""Post-correction verification for the 2026-11-29 dispatch (all-bounced truth state)."""
import csv, os, re

BASE = "/home/z/my-project"
CRM = f"{BASE}/download/playbeat-sales-crm.csv"
D = f"{BASE}/download/outreach-drafts"
ok = True

def check(label, cond, detail=""):
    global ok
    print(("PASS " if cond else "FAIL ") + label + (f" — {detail}" if detail else ""))
    if not cond: ok = False

with open(CRM, newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
check("CRM 57 rows, 14 fields", len(rows) == 57 and all(len(r) == 14 for r in rows))
check("all 57 leads Researched (nobody reached)",
      all(r["status"] == "Researched" for r in rows), str({r["status"] for r in rows}))
check("no lastContacted set anywhere", all(r["lastContacted"] == "" for r in rows))
BOUNCED = ["PB-L-0001","PB-L-0032","PB-L-0005","PB-L-0012","PB-L-0009","PB-L-0023","PB-L-0033"]
ORIG_DUE = {"PB-L-0001":"2026-11-25","PB-L-0032":"2026-11-29","PB-L-0005":"2026-11-26",
            "PB-L-0012":"2026-11-26","PB-L-0009":"2026-11-26","PB-L-0023":"2026-11-28","PB-L-0033":"2026-11-29"}
by_id = {r["leadId"]: r for r in rows}
check("7 bounce-noted leads match dispatch set",
      all("BOUNCED" in by_id[l]["notes"] and "5.7.26" in by_id[l]["notes"] for l in BOUNCED))
check("nextFollowUp restored to original queue dates",
      all(by_id[l]["nextFollowUp"] == ORIG_DUE[l] for l in BOUNCED))
check("follow-up queue otherwise intact (13 due 11-30, 19 due 12-01)",
      sum(1 for r in rows if r["nextFollowUp"] == "2026-11-30") == 13 and
      sum(1 for r in rows if r["nextFollowUp"] == "2026-12-01") == 19)

sl = open(f"{D}/sent-log-2026-11-29.md", encoding="utf-8").read()
check("sent log keeps 7 submission rows + 7 message-IDs",
      sl.count("| SENT |") == 7 and len(re.findall(r"<\d+\.\d+\.\d+@playbeat\.digital>", sl)) == 7)
check("sent log post-mortem present with bounce mapping",
      "POST-MORTEM" in sl and "5.7.509" in sl and "postmaster@ibt.global" in sl)
check("post-mortem states 0 delivered / CRM reverted",
      "0 DELIVERED" in sl and "reverted to `Researched`" in sl)

SENT = ["2026-11-25_PB-L-0001_BARNES-Dubai_first-touch.md","2026-11-29_PB-L-0032_Funded-Trading-Plus_first-touch.md",
        "2026-11-27_PB-L-0005_Provident-Estate_first-touch.md","2026-11-27_PB-L-0012_Digital-Nexa_first-touch.md",
        "2026-11-27_PB-L-0009_Discovery-Summer_first-touch.md","2026-11-28_PB-L-0023_Leads-Dubai_first-touch.md",
        "2026-11-29_PB-L-0033_IBT_first-touch.md"]
QUEUED = ["2026-11-25_PB-L-0002_White-and-Co-Real-Estate_first-touch.md","2026-11-25_PB-L-0003_Living-Learning-English_first-touch.md",
          "2026-11-28_PB-L-0019_Blue-Guardian_first-touch.md","2026-11-28_PB-L-0020_Keystone-Tutors_first-touch.md",
          "2026-11-29_PB-L-0013_Growth-Rhino_first-touch.md"]
for f in SENT:
    t = open(f"{D}/{f}", encoding="utf-8").read()
    check(f"{f[:44]}… marked SUBMITTED-BOUNCED", "BOUNCED, 0 delivered" in t and "RE-SENT ONLY AFTER DNS FIX" not in t)
for f in QUEUED:
    t = open(f"{D}/{f}", encoding="utf-8").read()
    check(f"{f[:44]}… still NOT SENT", "NOT SENT" in t and "BOUNCED" not in t)

rd = open(f"{D}/README.md", encoding="utf-8").read()
check("README: corrected header", "7 submitted, 0 delivered — all bounced on DMARC; 5 queued" in rd)
check("README: bounce root cause documented", "v=spf1 -all" in rd and "empty 'p=' placeholders" in rd)
check("README: 7 rows marked BOUNCED", rd.count("**BOUNCED 2026-11-29 (DMARC)**") == 7)
check("README: no stale SENT marks", "**SENT 2026-11-29**" not in rd and "DISPATCH LIVE" not in rd)

rep = open(f"{BASE}/download/sales-reports/report-2026-11-29.md", encoding="utf-8").read()
check("report addendum 2 present + supersedes", "ADDENDUM 2 — CORRECTION: ALL 7 BOUNCED, 0 DELIVERED" in rep
      and "supersedes the delivery claim above" in rep)
check("report addendum 2 voids addendum 1 items 3+7", "Addendum 1 items voided by this correction" in rep)
check("report revenue truth intact", rep.count("$0.00 verified") >= 2)

pw = open("/home/z/my-project/scripts/spacemail_smtp_sales.txt", encoding="utf-8").read().split("SMTP_PASS=")[1].splitlines()[0].strip()
leaks = []
for root, dirs, files in os.walk(f"{BASE}/download"):
    for f in files:
        p = os.path.join(root, f)
        try:
            if pw in open(p, encoding="utf-8", errors="ignore").read():
                leaks.append(p)
        except Exception:
            pass
check("no password leakage in download/", not leaks, str(leaks))

print("\nRESULT:", "ALL CHECKS PASSED" if ok else "FAILURES PRESENT")
