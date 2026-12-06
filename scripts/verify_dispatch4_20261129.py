#!/usr/bin/env python3
"""Post-dispatch-4 verification: CRM, sent logs, draft banners, README, report,
close-kit artifacts, credential-leak scan, and live DNS (dnspython). Truth rules
enforced. Never prints secrets."""
import csv
import json
import os
import re

import dns.resolver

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
check("exactly 16 Contacted", len(c) == 16, str(len(c)))
check("41 Researched", sum(1 for r in rows if r["status"] == "Researched") == 41)
D4 = ["PB-L-0018", "PB-L-0010", "PB-L-0051", "PB-L-0034", "PB-L-0017"]
c_d4 = [r for r in c if r["leadId"] in D4]
check("d4 leads all Contacted, lastContacted=2026-11-29, nextFollowUp=2026-12-03",
      len(c_d4) == 5 and all(r["lastContacted"] == "2026-11-29" and
                             r["nextFollowUp"] == "2026-12-03" for r in c_d4))
check("d4 notes carry dispatch-4 acceptance + transport",
      all("SENT (dispatch 4" in r["notes"] and "mail.spacemail.com:465" in r["notes"] for r in c_d4))
check("d4 notes are first-touch (no prior dispatch history)",
      all("BOUNCED" not in r["notes"] for r in c_d4))
FIX = {"PB-L-0017": "enquiry@amaaudit.com", "PB-L-0051": "info@mfd-services.com",
       "PB-L-0018": "enquiries@londondoctorsclinic.co.uk", "PB-L-0010": "info@skola.co.uk",
       "PB-L-0034": "home@dijones.com.au"}
check("channel records corrected with provenance",
      all(r["contactChannel"].startswith(FIX[r["leadId"]]) for r in c_d4))
ev = sum(int(r["expectedValueUsd"]) for r in c)
check("combined EV of contacted leads = $67,490", ev == 67490, str(ev))

# --- sent logs ---
d4 = json.load(open(f"{BASE}/scripts/sent_log_20261129_d4.json"))
check("d4 JSON: 5 results, all SENT", len(d4["results"]) == 5 and
      all(r["status"] == "SENT" for r in d4["results"]))
sl = open(f"{D}/sent-log-2026-11-29.md", encoding="utf-8").read()
check("sent-log: DISPATCH 4 section present", "DISPATCH 4" in sl)
check("sent-log: 23 message-IDs total (7+7+4+5)",
      len(re.findall(r"<\d+\.\d+\.\d+@playbeat\.digital>", sl)) == 23,
      str(len(re.findall(r"<\d+\.\d+\.\d+@playbeat\.digital>", sl))))
check("sent-log: dispatch-1 post-mortem intact", "POST-MORTEM" in sl and "0 DELIVERED" in sl)
check("sent-log: d4 recipient-verification note present",
      "enquiry@amaaudit.com" in sl and "corrected as typo" in sl)

# --- draft banners ---
D4FILES = {"PB-L-0018": "2026-11-29_PB-L-0018_London-Doctors-Clinic_first-touch.md",
           "PB-L-0010": "2026-11-29_PB-L-0010_SKOLA_first-touch.md",
           "PB-L-0051": "2026-11-29_PB-L-0051_MFD-Services_first-touch.md",
           "PB-L-0034": "2026-11-29_PB-L-0034_DJ-Jones-Real-Estate_first-touch.md",
           "PB-L-0017": "2026-11-29_PB-L-0017_AMA-Global-Auditing_first-touch.md"}
for lid, f in D4FILES.items():
    t = open(f"{D}/{f}", encoding="utf-8").read()
    check(f"{lid} draft marked SENT (DISPATCH 4)", "SENT (DISPATCH 4)" in t and
          "READY TO SEND" not in t.split("\n")[1])
    check(f"{lid} fact base intact", "Fact base (every claim traceable)" in t)

QUEUED = ["2026-11-25_PB-L-0002_White-and-Co-Real-Estate_first-touch.md",
          "2026-11-25_PB-L-0003_Living-Learning-English_first-touch.md",
          "2026-11-28_PB-L-0019_Blue-Guardian_first-touch.md",
          "2026-11-28_PB-L-0020_Keystone-Tutors_first-touch.md",
          "2026-11-29_PB-L-0013_Growth-Rhino_first-touch.md"]
for f in QUEUED:
    t = open(f"{D}/{f}", encoding="utf-8").read()
    check(f"{f[:44]}… still NOT SENT", "NOT SENT" in t and "DISPATCH 4" not in t)

# --- README ---
rd = open(f"{D}/README.md", encoding="utf-8").read()
check("README: header 16 SENT", "16 SENT today: 7 d2 + 4 d3 + 5 d4" in rd)
check("README: DISPATCH 4 block", "DISPATCH 4 — 2026-11-29 ~07:03 UTC" in rd)
check("README: 5 rows marked SENT (dispatch 4)", rd.count("**SENT (dispatch 4) 2026-11-29**") == 5)
check("README: pipeline line 16/41", "16 leads `Contacted`" in rd and "41 `Researched`" in rd)
check("README: Addendum-5 correction noted", "disproved that" in rd)

# --- report + close-kit ---
rep = open(f"{BASE}/download/sales-reports/report-2026-11-29.md", encoding="utf-8").read()
check("report: Addendum 6 present", "ADDENDUM 6 — OWNER: \"GET A VERIFIED SALE\"" in rep)
check("report: wallet-inflow truth recorded", "$1,920.99" in rep and "NOT PlayBeat sales" in rep)
check("report: revenue truth intact", "$0.00 verified" in rep)
ck = open(f"{BASE}/download/sales-reports/close-kit-quotation-template.md", encoding="utf-8").read()
check("close-kit: quotation + USDT terms + watcher doc",
      "TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59" in ck and "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t" in ck)
led = json.load(open(f"{BASE}/download/usdt-invoice-ledger.json"))
check("invoice ledger empty, revenue 0.00", led["invoices"] == [] and
      led["revenueVerifiedUsd"] == 0.00)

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

# --- live DNS (dnspython, authoritative) ---
boot = dns.resolver.Resolver(); boot.lifetime = 10
ns_ips = [str(rr) for ns in ("ned.ns.cloudflare.com", "elma.ns.cloudflare.com")
          for rr in boot.resolve(ns, "A")]
r = dns.resolver.Resolver(configure=False); r.nameservers = ns_ips; r.lifetime = 15
txts = ["".join(s.decode() for s in rr.strings) for rr in r.resolve("playbeat.digital", "TXT")]
spf = [t for t in txts if t.startswith("v=spf1")]
check("DNS: SPF includes spf.spacemail.com", bool(spf) and "include:spf.spacemail.com" in spf[0], spf[0])
dm = ["".join(s.decode() for s in rr.strings) for rr in r.resolve("_dmarc.playbeat.digital", "TXT")]
check("DNS: DMARC p=none published", bool(dm) and "p=none" in dm[0], dm[0])

print("\nRESULT:", "ALL CHECKS PASSED" if ok else "FAILURES PRESENT")
