#!/usr/bin/env python3
"""Post-dispatch-2 verification: CRM, sent logs, draft banners, README, report,
credential-leak scan, and live DNS state. Truth rules enforced. Never prints secrets."""
import csv
import json
import os
import re
import subprocess

BASE = "/home/z/my-project"
CRM = f"{BASE}/download/playbeat-sales-crm.csv"
D = f"{BASE}/download/outreach-drafts"
ok = True

def check(label, cond, detail=""):
    global ok
    print(("PASS " if cond else "FAIL ") + label + (f" — {detail}" if detail else ""))
    if not cond:
        ok = False

# --- CRM ---
with open(CRM, newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
check("CRM 57 rows, 14 fields", len(rows) == 57 and all(len(r) == 14 for r in rows))
c = [r for r in rows if r["status"] == "Contacted"]
check("exactly 11 Contacted", len(c) == 11, str(len(c)))
check("Contacted IDs correct",
      sorted(r["leadId"] for r in c) ==
      sorted(["PB-L-0001", "PB-L-0005", "PB-L-0009", "PB-L-0012",
              "PB-L-0022", "PB-L-0023", "PB-L-0032", "PB-L-0033",
              "PB-L-0047", "PB-L-0048", "PB-L-0049"]))
check("all Contacted: lastContacted=2026-11-29, nextFollowUp=2026-12-03",
      all(r["lastContacted"] == "2026-11-29" and r["nextFollowUp"] == "2026-12-03" for r in c))
D2_IDS = {"PB-L-0001", "PB-L-0005", "PB-L-0009", "PB-L-0012", "PB-L-0023", "PB-L-0032", "PB-L-0033"}
D3_IDS = {"PB-L-0022", "PB-L-0047", "PB-L-0048", "PB-L-0049"}
c_d2 = [r for r in c if r["leadId"] in D2_IDS]
c_d3 = [r for r in c if r["leadId"] in D3_IDS]
check("d2 notes carry dispatch-2 acceptance + transport",
      len(c_d2) == 7 and all("SENT (dispatch 2" in r["notes"] and "mail.spacemail.com:465" in r["notes"]
                             for r in c_d2))
check("d2 notes keep dispatch-1 bounce history",
      all("BOUNCED" in r["notes"] for r in c_d2))
check("d3 notes carry dispatch-3 acceptance + first-touch",
      len(c_d3) == 4 and all("SENT (dispatch 3" in r["notes"] and "mail.spacemail.com:465" in r["notes"]
                             for r in c_d3))
check("46 Researched", sum(1 for r in rows if r["status"] == "Researched") == 46)

# --- sent logs ---
d2 = json.load(open(f"{BASE}/scripts/sent_log_20261129_d2.json"))
check("d2 JSON: 7 results, all SENT",
      len(d2["results"]) == 7 and all(r["status"] == "SENT" for r in d2["results"]))
d3 = json.load(open(f"{BASE}/scripts/sent_log_20261129_d3.json"))
check("d3 JSON: 4 results, all SENT",
      len(d3["results"]) == 4 and all(r["status"] == "SENT" for r in d3["results"]))
sl = open(f"{D}/sent-log-2026-11-29.md", encoding="utf-8").read()
check("sent-log: DISPATCH 2 + 3 sections present", "DISPATCH 2" in sl and "DISPATCH 3" in sl)
check("sent-log: 18 message-IDs total (7+7+4)",
      len(re.findall(r"<\d+\.\d+\.\d+@playbeat\.digital>", sl)) == 18)
check("sent-log: dispatch-1 post-mortem intact",
      "POST-MORTEM" in sl and "0 DELIVERED" in sl)

# --- drafts ---
SENT = ["2026-11-25_PB-L-0001_BARNES-Dubai_first-touch.md",
        "2026-11-29_PB-L-0032_Funded-Trading-Plus_first-touch.md",
        "2026-11-27_PB-L-0005_Provident-Estate_first-touch.md",
        "2026-11-27_PB-L-0012_Digital-Nexa_first-touch.md",
        "2026-11-27_PB-L-0009_Discovery-Summer_first-touch.md",
        "2026-11-28_PB-L-0023_Leads-Dubai_first-touch.md",
        "2026-11-29_PB-L-0033_IBT_first-touch.md"]
D3 = ["2026-11-29_PB-L-0047_CFE-Marketing-Services_first-touch.md",
      "2026-11-29_PB-L-0048_Williams-Luxury-Homes_first-touch.md",
      "2026-11-29_PB-L-0049_DevsData_first-touch.md",
      "2026-11-29_PB-L-0022_REN-Real-Estate_first-touch.md"]
QUEUED = ["2026-11-25_PB-L-0002_White-and-Co-Real-Estate_first-touch.md",
          "2026-11-25_PB-L-0003_Living-Learning-English_first-touch.md",
          "2026-11-28_PB-L-0019_Blue-Guardian_first-touch.md",
          "2026-11-28_PB-L-0020_Keystone-Tutors_first-touch.md",
          "2026-11-29_PB-L-0013_Growth-Rhino_first-touch.md"]
for f in SENT:
    t = open(f"{D}/{f}", encoding="utf-8").read()
    check(f"{f[:44]}… SENT (DISPATCH 2)", "SENT (DISPATCH 2)" in t)
for f in D3:
    t = open(f"{D}/{f}", encoding="utf-8").read()
    check(f"{f[:44]}… SENT (DISPATCH 3)", "SENT (DISPATCH 3)" in t)
for f in QUEUED:
    t = open(f"{D}/{f}", encoding="utf-8").read()
    check(f"{f[:44]}… still NOT SENT", "NOT SENT" in t and "DISPATCH 2" not in t and "DISPATCH 3" not in t)

# --- README ---
rd = open(f"{D}/README.md", encoding="utf-8").read()
check("README: header", "11 SENT today: 7 delivered d2 + 4 accepted d3" in rd)
check("README: dispatch-2 block", "DISPATCH 2 — 2026-11-29 ~05:05 UTC: DELIVERED" in rd)
check("README: 7 rows marked SENT (dispatch 2)",
      rd.count("**SENT (dispatch 2) 2026-11-29**") == 7)
check("README: 4 rows marked SENT (dispatch 3)",
      rd.count("**SENT (dispatch 3) 2026-11-29**") == 4)
check("README: no stale BOUNCED marks", "**BOUNCED 2026-11-29 (DMARC)**" not in rd)
check("README: pipeline line", "11 leads `Contacted`" in rd and "46 `Researched`" in rd)

# --- report ---
rep = open(f"{BASE}/download/sales-reports/report-2026-11-29.md", encoding="utf-8").read()
check("report: Addendum 4 present", "ADDENDUM 4 — OWNER FIXED DNS LIVE" in rep)
check("report: Addendum 5 present", "ADDENDUM 5 — REVENUE PUSH" in rep)
check("report: dispatch-2 result recorded", "7/7 accepted" in rep)
check("report: autoresponder NOT counted as human reply",
      "NOT counted as a human reply" in rep)
check("report: revenue truth intact", rep.count("$0.00 verified") >= 4)

# --- credential hygiene ---
pw = open(f"{BASE}/scripts/spacemail_smtp_sales.txt", encoding="utf-8").read() \
        .split("SMTP_PASS=")[1].splitlines()[0].strip()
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

# --- live DNS state ---
def txt(name, ns="ned.ns.cloudflare.com"):
    r = subprocess.run(["nslookup", "-type=TXT", name, ns],
                       capture_output=True, text=True, timeout=20)
    return [l.split("text = ", 1)[1].strip().strip('"')
            for l in r.stdout.splitlines() if "text =" in l]
spf = [t for t in txt("playbeat.digital") if t.startswith("v=spf1")]
check("DNS: SPF includes spf.spacemail.com",
      bool(spf) and "include:spf.spacemail.com" in spf[0], spf[0] if spf else "")
dmarc = txt("_dmarc.playbeat.digital")
check("DNS: DMARC p=none published",
      bool(dmarc) and "p=none" in dmarc[0], dmarc[0] if dmarc else "")
dk = txt("spacemail._domainkey.playbeat.digital")
check("DNS: DKIM still placeholder (documented as pending)",
      bool(dk) and dk[0].startswith("v=DKIM1"), dk[0] if dk else "NXDOMAIN")

print("\nRESULT:", "ALL CHECKS PASSED" if ok else "FAILURES PRESENT")
