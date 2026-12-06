#!/usr/bin/env python3
"""REPLY 1 / QUOTATION to PB-L-0051 MFD Services (Muhammad Ehsan, CEO) — inbound
request 2026-11-29 09:54 +0300 asking for (1) formal B2B quotation, (2) pricing
structure. Sends via SpaceMail SMTP 465 as sales@playbeat.digital. Catalog figures
quoted verbatim from PlayBeat-Commercial-Catalog.xlsx. Unique payment references
PB-20261129-001 (BW-PORTAL) / PB-20261129-002 (BW-CMS). Truth rules: no revenue
counted until on-chain USDT verification; ledger entries recorded as 'offered'."""
import csv
import json
import re
import ssl
import sys
import time
from datetime import datetime, timezone
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
import smtplib

BASE = "/home/z/my-project"
CRM = f"{BASE}/download/playbeat-sales-crm.csv"
CREDS = f"{BASE}/scripts/spacemail_smtp_sales.txt"
LEDGER = f"{BASE}/download/usdt-invoice-ledger.json"
SENTLOG_MD = f"{BASE}/download/outreach-drafts/sent-log-2026-11-29.md"
SENTLOG_JSON = f"{BASE}/scripts/sent_log_20261129_reply1.json"

creds = {}
for line in open(CREDS, encoding="utf-8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        creds[k.strip()] = v.strip()
FROM = f"{creds['FROM_NAME']} <{creds['FROM_ADDR']}>"

TO = "ehsan@finsoulnetwork.com"
THEIR_MSGID = "<3c6901dd7fce$7b72bb10$72583130$@finsoulnetwork.com>"
SUBJECT = "RE: A gated client portal for your audit and consultancy engagements"

BODY = """Dear Mr. Ehsan,

Thank you for the prompt response - happy to share the formal quotation you asked for.

1. FORMAL B2B QUOTATION - SERVICE PACKAGES

Package A - Custom Multi-page Business Portal (recommended; the system from our introduction)
- What it is: a gated digital workspace where clients and partners log in, download documents, open tickets and track requests.
- Included: authenticated client/partner workspaces; document vault + support routing; audit-trail moderation console.
- Deployment: cloud (Cloudflare/Vercel), managed deploy; delivery 3-4 weeks from kickoff.
- Support: SLA + priority (Enterprise tier terms).
- Price: USD 6,400 one-time project license (international list).
- License: commercial deployment rights; source code IP stays with PlayBeat unless separately authorized in writing.

Package B - Enterprise Company Website + Admin CMS (lighter corporate option)
- What it is: corporate website plus a publishing dashboard so your team ships pages, press releases and case studies without developers.
- Included: 12+ modular sections with CMS collections; role-based admin publishing studio; multi-language readiness + SEO automation.
- Deployment: cloud (Cloudflare/Vercel), managed deploy; delivery 2-3 weeks.
- Support: 90-day defect fix + configuration help (Professional tier terms).
- Price: USD 3,100 one-time project license (international list).

2. PRICING STRUCTURE

Our model is fixed-scope productized deployment (one-time project price, support included per the tier above) rather than per-transaction billing. For a per-client white-label arrangement or an ongoing-support retainer across your vendor panel, we can scope that separately - happy to discuss structure on a call.

3. PAYMENT & ONBOARDING

USDT (TRC-20 only) to the official PlayBeat wallet TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59 - unique reference PB-20261129-001 (Package A) or PB-20261129-002 (Package B) - send exactly the invoiced amount to the cent so the on-chain transaction is identifiable. PayPal invoice available on request. Delivery starts the moment the transfer verifies on-chain (15+ TRON confirmations, transaction status SUCCESS); live rail details: https://playbeat.digital/api/payments/usdt/config

Would a 15-minute walkthrough this week work? I can show the portal workflow mapped to your audit and consultancy engagements live.

PlayBeat Digital - sales@playbeat.digital - playbeat.digital
"""

msg = EmailMessage()
msg["From"] = FROM
msg["To"] = TO
msg["Subject"] = SUBJECT
msg["Reply-To"] = creds["FROM_ADDR"]
msg["Date"] = formatdate(localtime=False)
msg["Message-ID"] = make_msgid(domain="playbeat.digital")
msg["In-Reply-To"] = THEIR_MSGID
msg["References"] = THEIR_MSGID
msg.set_content(BODY)

smtp = smtplib.SMTP_SSL(creds["SMTP_HOST"], int(creds["SMTP_PORT_SSL"]), timeout=25,
                        context=ssl.create_default_context())
code, resp = smtp.login(creds["SMTP_USER"], creds["SMTP_PASS"])
assert 200 <= code <= 399, f"login refused: {code}"
print(f"AUTH OK (code {code})")
smtp.send_message(msg)
mid = msg["Message-ID"]
print(f"SENT quotation -> {TO}  [{mid}]")
smtp.quit()

now_utc = datetime.now(timezone.utc).strftime("%H:%M")

# --- ledger: register the two offered invoices ---
led = json.load(open(LEDGER, encoding="utf-8"))
for ref, sku, tier, amount in (("PB-20261129-001", "PB-SVC-BW-PORTAL", "Enterprise", 6400.00),
                               ("PB-20261129-002", "PB-SVC-BW-CMS", "Professional", 3100.00)):
    led["invoices"].append({
        "reference": ref, "leadId": "PB-L-0051", "company": "MFD Solution Services",
        "sku": sku, "tier": tier, "amountUsd": amount, "issuedAt": "2026-11-29",
        "status": "offered", "sentTo": TO, "quotationMessageId": mid})
json.dump(led, open(LEDGER, "w"), indent=1)
print("ledger: 2 invoices registered as 'offered'")

# --- CRM: PB-L-0051 -> Qualified, note appended ---
with open(CRM, newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    fields = reader.fieldnames
    rows = list(reader)
for row in rows:
    if row["leadId"] == "PB-L-0051":
        row["status"] = "Qualified"
        row["nextFollowUp"] = "2026-12-01"
        row["notes"] = (row["notes"] +
            " | HUMAN REPLY 2026-11-29 09:54 +0300 (06:54 UTC, ~5 min after dispatch 4) from "
            "Muhammad Ehsan, CEO, MFD Solution Services (ehsan@finsoulnetwork.com; signature "
            "matches CRM's published WhatsApp +966548656146 and mfd-services.com). No "
            "Auto-Submitted headers. Requests: (1) formal B2B quotation of service packages, "
            "(2) market-competitive pricing structure (per transaction / monthly retainer / per "
            "client) for onboarding to their vendor panel. Status -> Qualified. QUOTATION SENT "
            f"(reply 1) 2026-11-29 ~{now_utc} UTC via {creds['FROM_ADDR']} to {TO} [{mid}]: "
            "Package A PB-SVC-BW-PORTAL $6,400 ref PB-20261129-001 + Package B PB-SVC-BW-CMS "
            "$3,100 ref PB-20261129-002 (catalog figures verbatim; no discount applied; "
            "white-label/retainer scoped separately, owner approval required). Payment: USDT "
            "TRC-20 official wallet, exact amount to the cent, delivery after 15+ TRON "
            "confirmations. Ledger updated (2 invoices 'offered'). Follow-up due 2026-12-01. "
            "REVENUE STILL $0.00 until on-chain verification.")
        break
with open(CRM, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader(); w.writerows(rows)
print("CRM: PB-L-0051 -> Qualified")

# --- sent-log JSON + MD section ---
json.dump({"date": "2026-11-29", "type": "reply-quotation", "leadId": "PB-L-0051",
           "to": TO, "subject": SUBJECT, "status": "SENT", "messageId": mid,
           "sentAtUtc": now_utc,
           "invoices": [{"reference": "PB-20261129-001", "sku": "PB-SVC-BW-PORTAL", "amountUsd": 6400.00},
                        {"reference": "PB-20261129-002", "sku": "PB-SVC-BW-CMS", "amountUsd": 3100.00}]},
          open(SENTLOG_JSON, "w"), indent=1)
with open(SENTLOG_MD, "a") as f:
    f.write("\n---\n\n")
    f.write(f"## REPLY 1 / QUOTATION — PB-L-0051 MFD Services — 2026-11-29 ~{now_utc} UTC\n\n")
    f.write("INBOUND: Muhammad Ehsan, CEO, MFD Solution Services (ehsan@finsoulnetwork.com) replied ")
    f.write("2026-11-29 09:54 +0300 — ~5 min after dispatch 4 — requesting a formal B2B quotation and ")
    f.write("pricing structure for vendor-panel onboarding. Human reply (no Auto-Submitted headers; ")
    f.write("signature matches published WhatsApp +966548656146 / mfd-services.com).\n\n")
    f.write("| Lead | Recipient | Content | Result | Message-ID |\n| --- | --- | --- | --- | --- |\n")
    f.write(f"| PB-L-0051 | {TO} | Quotation: BW-PORTAL $6,400 (ref PB-20261129-001) + BW-CMS $3,100 ")
    f.write("(ref PB-20261129-002); pricing-structure answer; USDT TRC-20 terms | SENT | " + mid + " |\n")
    f.write("\nCRM: PB-L-0051 -> Qualified, follow-up 2026-12-01. Ledger: 2 invoices 'offered'. ")
    f.write("Revenue unchanged $0.00 until on-chain USDT verification (15+ confirmations, exact-amount match).\n")
print("sent-log updated")
