#!/usr/bin/env python3
"""Post-dispatch verification for the 2026-11-29 send."""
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
c = [r for r in rows if r["status"] == "Contacted"]
check("exactly 7 Contacted", len(c) == 7, str(len(c)))
check("Contacted leads correct",
      sorted(r["leadId"] for r in c) == sorted(["PB-L-0001","PB-L-0032","PB-L-0005","PB-L-0012","PB-L-0009","PB-L-0023","PB-L-0033"]))
check("all Contacted: lastContacted=2026-11-29, nextFollowUp=2026-12-03",
      all(r["lastContacted"] == "2026-11-29" and r["nextFollowUp"] == "2026-12-03" for r in c))
check("all Contacted notes record SENT + transport",
      all("SENT 2026-11-29" in r["notes"] and "mail.spacemail.com:465" in r["notes"] for r in c))
check("50 Researched unchanged", sum(1 for r in rows if r["status"] == "Researched") == 50)

sl = open(f"{D}/sent-log-2026-11-29.md", encoding="utf-8").read()
check("sent log has 7 SENT rows", sl.count("| SENT |") == 7)
check("sent log has 7 message-IDs", len(re.findall(r"<\d+\.\d+\.\d+@playbeat\.digital>", sl)) == 7)

SENT = ["2026-11-25_PB-L-0001_BARNES-Dubai_first-touch.md","2026-11-29_PB-L-0032_Funded-Trading-Plus_first-touch.md",
        "2026-11-27_PB-L-0005_Provident-Estate_first-touch.md","2026-11-27_PB-L-0012_Digital-Nexa_first-touch.md",
        "2026-11-27_PB-L-0009_Discovery-Summer_first-touch.md","2026-11-28_PB-L-0023_Leads-Dubai_first-touch.md",
        "2026-11-29_PB-L-0033_IBT_first-touch.md"]
QUEUED = ["2026-11-25_PB-L-0002_White-and-Co-Real-Estate_first-touch.md","2026-11-25_PB-L-0003_Living-Learning-English_first-touch.md",
          "2026-11-28_PB-L-0019_Blue-Guardian_first-touch.md","2026-11-28_PB-L-0020_Keystone-Tutors_first-touch.md",
          "2026-11-29_PB-L-0013_Growth-Rhino_first-touch.md"]
for f in SENT:
    t = open(f"{D}/{f}", encoding="utf-8").read()
    check(f"{f[:44]}… marked SENT", "SENT 2026-11-29" in t and "still NOT SENT" not in t)
for f in QUEUED:
    t = open(f"{D}/{f}", encoding="utf-8").read()
    check(f"{f[:44]}… still NOT SENT", "NOT SENT" in t and "SENT 2026-11-29" not in t)

rd = open(f"{D}/README.md", encoding="utf-8").read()
check("README: 7 SENT / 5 queued header", "7 SENT, 5 queued" in rd)
check("README: dispatch-live block", "DISPATCH LIVE 2026-11-29" in rd)
check("README: sent-log referenced", "sent-log-2026-11-29.md" in rd)

rep = open(f"{BASE}/download/sales-reports/report-2026-11-29.md", encoding="utf-8").read()
check("report addendum present", "ADDENDUM — FIRST DISPATCH EXECUTED 2026-11-29" in rep)
check("addendum lists 7 sent leads", "BARNES Dubai (72) → Funded Trading Plus (70)" in rep)

# credential leak check: password must appear ONLY in the 600-perm creds file (scripts/, outside download/)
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
for f in ("sent-log-2026-11-29.md",) + tuple(SENT):
    check(f"no password in {f[:40]}…", pw not in open(f"{D}/{f}", encoding="utf-8").read())

print("\nRESULT:", "ALL CHECKS PASSED" if ok else "FAILURES PRESENT")
