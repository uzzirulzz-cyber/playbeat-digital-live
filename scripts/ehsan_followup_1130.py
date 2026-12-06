#!/usr/bin/env python3
"""FOLLOW-UP NUDGE to PB-L-0051 MFD Services (Muhammad Ehsan, CEO) — 2026-11-30.
Owner gave explicit go in IM session 2026-11-30 ("yes" to email follow-up to Ehsan
today). Same thread as quotation reply (RE: A gated client portal...). Content mirrors
the owner-approved WhatsApp nudge text: quotation summary + refs, 15-min walkthrough
offer, white-label/retainer scoping offer (no new numbers — scoping needs owner approval).
Truth rules: invoice ledger untouched (2 invoices stay 'offered'); revenue $0.00 until
on-chain USDT verification; credentials never printed."""
import csv
import json
import ssl
from datetime import datetime, timezone
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
import smtplib

BASE = "/home/z/my-project"
CRM = f"{BASE}/download/playbeat-sales-crm.csv"
CREDS = f"{BASE}/scripts/spacemail_smtp_sales.txt"
DRAFT_MD = f"{BASE}/download/outreach-drafts/reply-drafts/email-followup-ehsan-20261130.md"
SENTLOG_1130 = f"{BASE}/download/outreach-drafts/sent-log-2026-11-30.md"
SENTLOG_1129 = f"{BASE}/download/outreach-drafts/sent-log-2026-11-29.md"

creds = {}
for line in open(CREDS, encoding="utf-8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        creds[k.strip()] = v.strip()
FROM = f"{creds['FROM_NAME']} <{creds['FROM_ADDR']}>"

TO = "ehsan@finsoulnetwork.com"
THEIR_MSGID = "<3c6901dd7fce$7b72bb10$72583130$@finsoulnetwork.com>"
OUR_QUOTE_MSGID = "<179593571915.4818.2057030584252152193@playbeat.digital>"
SUBJECT = "RE: A gated client portal for your audit and consultancy engagements"

BODY = """Dear Mr. Ehsan,

Following up on the formal quotation we sent yesterday (2026-11-29). A compact summary for easy internal circulation at MFD:

- Package A - Custom Multi-page Business Portal: USD 6,400 one-time project license, ref PB-20261129-001 (delivery 3-4 weeks from kickoff, Enterprise-tier support).
- Package B - Enterprise Company Website + Admin CMS: USD 3,100 one-time project license, ref PB-20261129-002 (delivery 2-3 weeks, Professional-tier support).
- Payment: USDT (TRC-20 only) to the official PlayBeat wallet, exactly the invoiced amount with the package reference; PayPal invoice available on request. Delivery starts the moment the transfer verifies on-chain.

Two things we can add if useful for your vendor panel:

1. A 15-minute live walkthrough this week - I can show the portal workflow mapped to your audit and consultancy engagements.
2. If a per-client white-label arrangement or a monthly-support retainer across the panel fits better than one-time licenses, we can scope that structure on the same call.

Is there anything else you need from our side - technical detail, scope references, or a tailored split of the packages - to move the quotation through your onboarding?

PlayBeat Digital - sales@playbeat.digital - playbeat.digital

(If you would rather not receive further follow-ups on this, a one-word reply is enough and we will stop immediately.)
"""

msg = EmailMessage()
msg["From"] = FROM
msg["To"] = TO
msg["Subject"] = SUBJECT
msg["Reply-To"] = creds["FROM_ADDR"]
msg["Date"] = formatdate(localtime=False)
msg["Message-ID"] = make_msgid(domain="playbeat.digital")
msg["In-Reply-To"] = OUR_QUOTE_MSGID
msg["References"] = f"{THEIR_MSGID} {OUR_QUOTE_MSGID}"
msg.set_content(BODY)

now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")

# --- 1. save the draft copy BEFORE sending (audit trail) ---
with open(DRAFT_MD, "w", encoding="utf-8") as f:
    f.write(f"# Email follow-up nudge — Muhammad Ehsan (MFD Solution Services) — 2026-11-30\n\n")
    f.write(f"Owner go: explicit 'yes' in IM session 2026-11-30 (~{now_utc[11:16]} UTC) to ")
    f.write("'Give me the go on an email follow-up to Ehsan today'. Same thread as quotation ")
    f.write(f"reply; In-Reply-To {OUR_QUOTE_MSGID}. Content mirrors the owner-approved WhatsApp ")
    f.write("nudge (2026-11-29). No new pricing (white-label/retainer numbers still pending owner approval).\n\n")
    f.write(f"- To: {TO}\n- From: sales@playbeat.digital (PlayBeat Digital)\n")
    f.write(f"- Subject: {SUBJECT}\n\n```text\n{BODY}```\n")
print(f"draft saved -> {DRAFT_MD}")

# --- 2. send ---
smtp = smtplib.SMTP_SSL(creds["SMTP_HOST"], int(creds["SMTP_PORT_SSL"]), timeout=25,
                        context=ssl.create_default_context())
code, resp = smtp.login(creds["SMTP_USER"], creds["SMTP_PASS"])
assert 200 <= code <= 399, f"login refused: {code}"
print(f"AUTH OK (code {code})")
smtp.send_message(msg)
mid = msg["Message-ID"]
print(f"SENT follow-up -> {TO}  [{mid}]")
smtp.quit()

# --- 3. CRM note append (status stays Qualified; next follow-up moved 12-01 -> 12-02) ---
with open(CRM, newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    fields = reader.fieldnames
    rows = list(reader)
for row in rows:
    if row["leadId"] == "PB-L-0051":
        row["nextFollowUp"] = "2026-12-02"
        row["notes"] = (row["notes"] +
            f" | FOLLOW-UP NUDGE SENT 2026-11-30 ~{now_utc[11:16]} UTC to {TO} [{mid}] "
            "with owner's explicit go (IM session 2026-11-30). Content: quotation summary "
            "(Package A $6,400 ref PB-20261129-001 / Package B $3,100 ref PB-20261129-002), "
            "15-min walkthrough offer, white-label/retainer scoping offer (no new numbers), "
            "asked what is needed to move the quotation through onboarding. Opt-out line "
            "included. Status stays Qualified. Next follow-up 2026-12-02. Revenue still $0.00 "
            "until on-chain USDT verification.")
        break
with open(CRM, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader(); w.writerows(rows)
print("CRM: PB-L-0051 note appended, nextFollowUp -> 2026-12-02")

# --- 4. sent-log 2026-11-30 (new day file) + pointer in 11-29 file ---
with open(SENTLOG_1130, "w", encoding="utf-8") as f:
    f.write("# Sent log — 2026-11-30\n\n")
    f.write("Transport: SpaceMail SMTP, host mail.spacemail.com:465 (implicit TLS) — sender ")
    f.write("sales@playbeat.digital. Daily outbound cap 40–60; counter below.\n\n")
    f.write("## FOLLOW-UP 1 — PB-L-0051 MFD Services (Ehsan) — quotation nudge — ")
    f.write(f"2026-11-30 ~{now_utc[11:16]} UTC\n\n")
    f.write("Owner go: explicit 'yes' in IM session 2026-11-30 approving an email follow-up ")
    f.write("to Ehsan today (owner had already approved the WhatsApp variant on 2026-11-29; ")
    f.write("that rail is down pending owner's 4-step Meta token fix — see sent-log-2026-11-29). ")
    f.write("Thread continuity: same subject, In-Reply-To/References chained to the 2026-11-29 ")
    f.write("quotation reply. Draft archived at outreach-drafts/reply-drafts/email-followup-ehsan-20261130.md.\n\n")
    f.write("| # | Lead | Recipient | Content | Result | Message-ID |\n")
    f.write("| --- | --- | --- | --- | --- | --- |\n")
    f.write(f"| 1 | PB-L-0051 | {TO} | Quotation nudge: Package A $6,400 ref PB-20261129-001 + ")
    f.write("Package B $3,100 ref PB-20261129-002; 15-min walkthrough offer; white-label/retainer ")
    f.write("scoping; ask re onboarding | SENT (owner go) | " + mid + " |\n\n")
    f.write(f"Outbound total 2026-11-30: 1 (cap 40–60). CRM: PB-L-0051 stays Qualified, ")
    f.write("nextFollowUp -> 2026-12-02. Ledger: 2 invoices stay 'offered' (PB-20261129-001 ")
    f.write("$6,400, PB-20261129-002 $3,100). Revenue: $0.00 verified until a ledger-matched ")
    f.write("USDT TRC-20 payment clears 15+ confirmations with explorer hash.\n")
with open(SENTLOG_1129, "a", encoding="utf-8") as f:
    f.write("\n---\n\n## WATCH LOG — 2026-11-30\n\n")
    f.write(f"- ~{now_utc[11:16]} UTC: FOLLOW-UP 1 sent to PB-L-0051 Ehsan (owner go in IM). ")
    f.write("Full entry in sent-log-2026-11-30.md. Daily watch runs 2026-11-30 03:00 +08 and ")
    f.write("11:00 +08 found 0 new messages (inbox at 14-message baseline).\n")
print("sent-log 2026-11-30 created; pointer appended to sent-log-2026-11-29.md")
