#!/usr/bin/env python3
"""Final end-of-session truth verification for 2026-11-29 (dispatches 2-4, reply 1,
close-kit, ledger, DNS, credential hygiene). Never prints secrets."""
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
q = [r for r in rows if r["status"] == "Qualified"]
check("15 Contacted", len(c) == 15, str(len(c)))
check("1 Qualified — PB-L-0051", len(q) == 1 and q[0]["leadId"] == "PB-L-0051")
check("41 Researched", sum(1 for r in rows if r["status"] == "Researched") == 41)
mfd = q[0]
check("PB-L-0051: human-reply note + quotation note + refs",
      "HUMAN REPLY 2026-11-29" in mfd["notes"] and "QUOTATION SENT" in mfd["notes"] and
      "PB-20261129-001" in mfd["notes"] and "PB-20261129-002" in mfd["notes"])
check("PB-L-0051 follow-up 2026-12-01", mfd["nextFollowUp"] == "2026-12-01")
d4_rest = [r for r in c if r["leadId"] in ("PB-L-0018", "PB-L-0010", "PB-L-0034", "PB-L-0017")]
check("4 remaining d4 leads Contacted w/ dispatch-4 notes",
      len(d4_rest) == 4 and all("SENT (dispatch 4" in r["notes"] for r in d4_rest))
ev = sum(int(r["expectedValueUsd"]) for r in c + q)
check("combined EV of active pipeline = $67,490", ev == 67490, str(ev))

# --- logs ---
r1 = json.load(open(f"{BASE}/scripts/sent_log_20261129_reply1.json"))
check("reply1 JSON: SENT to ehsan@finsoulnetwork.com with 2 invoices",
      r1["status"] == "SENT" and r1["to"] == "ehsan@finsoulnetwork.com" and
      len(r1["invoices"]) == 2)
led = json.load(open(f"{BASE}/download/usdt-invoice-ledger.json"))
check("ledger: 2 invoices offered, amounts 6400/3100, revenue 0.00",
      len(led["invoices"]) == 2 and
      sorted(i["amountUsd"] for i in led["invoices"]) == [3100.00, 6400.00] and
      all(i["status"] == "offered" for i in led["invoices"]) and
      led["revenueVerifiedUsd"] == 0.00)
check("ledger: references unique + distinct amounts self-identify",
      len({i["reference"] for i in led["invoices"]}) == 2)
sl = open(f"{D}/sent-log-2026-11-29.md", encoding="utf-8").read()
check("sent-log: REPLY 1 / QUOTATION section",
      "REPLY 1 / QUOTATION — PB-L-0051 MFD Services" in sl and
      "<179593571915.4818.2057030584252152193@playbeat.digital>" in sl)
check("sent-log: 24 message-IDs total (7+7+4+5+1)",
      len(re.findall(r"<\d+\.\d+\.\d+@playbeat\.digital>", sl)) == 24,
      str(len(re.findall(r"<\d+\.\d+\.\d+@playbeat\.digital>", sl))))
check("sent-log: dispatch-1 post-mortem intact", "POST-MORTEM" in sl and "0 DELIVERED" in sl)
d4 = json.load(open(f"{BASE}/scripts/sent_log_20261129_d4.json"))
check("d4 JSON: 5 results, all SENT",
      len(d4["results"]) == 5 and all(r["status"] == "SENT" for r in d4["results"]))

# --- drafts ---
for lid, f in {"PB-L-0018": "2026-11-29_PB-L-0018_London-Doctors-Clinic_first-touch.md",
               "PB-L-0010": "2026-11-29_PB-L-0010_SKOLA_first-touch.md",
               "PB-L-0051": "2026-11-29_PB-L-0051_MFD-Services_first-touch.md",
               "PB-L-0034": "2026-11-29_PB-L-0034_DJ-Jones-Real-Estate_first-touch.md",
               "PB-L-0017": "2026-11-29_PB-L-0017_AMA-Global-Auditing_first-touch.md"}.items():
    t = open(f"{D}/{f}", encoding="utf-8").read()
    check(f"{lid} draft marked SENT (DISPATCH 4)", "SENT (DISPATCH 4)" in t)
    check(f"{lid} fact base intact", "Fact base (every claim traceable)" in t)
QUEUED = ["2026-11-25_PB-L-0002_White-and-Co-Real-Estate_first-touch.md",
          "2026-11-25_PB-L-0003_Living-Learning-English_first-touch.md",
          "2026-11-28_PB-L-0019_Blue-Guardian_first-touch.md",
          "2026-11-28_PB-L-0020_Keystone-Tutors_first-touch.md",
          "2026-11-29_PB-L-0013_Growth-Rhino_first-touch.md"]
for f in QUEUED:
    t = open(f"{D}/{f}", encoding="utf-8").read()
    check(f"{f[:40]}… still NOT SENT", "NOT SENT" in t and "DISPATCH 4" not in t)

# --- README + report + close-kit ---
rd = open(f"{D}/README.md", encoding="utf-8").read()
check("README: header + REPLIED-QUOTED marker",
      "16 SENT today: 7 d2 + 4 d3 + 5 d4" in rd and "1 REPLIED-QUOTED" in rd)
check("README: pipeline 15 Contacted + 1 Qualified",
      "15 leads `Contacted`" in rd and "1 `Qualified`" in rd)
check("README: queue row 19 shows reply", "REPLIED — Qualified; quotation sent" in rd)
rep = open(f"{BASE}/download/sales-reports/report-2026-11-29.md", encoding="utf-8").read()
check("report: Addendum 7 (human reply + quotation)", "ADDENDUM 7 — FIRST HUMAN REPLY" in rep and
      "PB-20261129-001" in rep)
check("report: wallet-inflow truth + revenue truth",
      "$1,920.99" in rep and "NOT PlayBeat sales" in rep and "$0.00 verified" in rep)
ck = open(f"{BASE}/download/sales-reports/close-kit-quotation-template.md", encoding="utf-8").read()
check("close-kit: quotation template + USDT policy terms",
      "TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59" in ck and "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t" in ck and
      "usdt_watch_1129.py" in ck)

# --- spelling consistency (AMA domain) ---
wrong = "enquiry@ama" + "udit.com"
bad = [f for f in os.listdir(f"{BASE}/download/outreach-drafts") if
       wrong in open(f"{D}/{f}", encoding="utf-8", errors="ignore").read()]
bad += [f for f in os.listdir(f"{BASE}/download/sales-reports") if
        wrong in open(f"{BASE}/download/sales-reports/{f}", encoding="utf-8", errors="ignore").read()]
check("no AMA domain spelling drift", not bad, str(bad))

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

# --- live DNS ---
boot = dns.resolver.Resolver(); boot.lifetime = 10
ns_ips = [str(rr) for ns in ("ned.ns.cloudflare.com", "elma.ns.cloudflare.com")
          for rr in boot.resolve(ns, "A")]
r = dns.resolver.Resolver(configure=False); r.nameservers = ns_ips; r.lifetime = 15
spf = ["".join(s.decode() for s in rr.strings) for rr in r.resolve("playbeat.digital", "TXT")]
spf = [t for t in spf if t.startswith("v=spf1")]
check("DNS: SPF includes spf.spacemail.com", bool(spf) and "include:spf.spacemail.com" in spf[0], spf[0])
dm = ["".join(s.decode() for s in rr.strings) for rr in r.resolve("_dmarc.playbeat.digital", "TXT")]
check("DNS: DMARC p=none published", bool(dm) and "p=none" in dm[0], dm[0])

print("\nRESULT:", "ALL CHECKS PASSED" if ok else "FAILURES PRESENT")
