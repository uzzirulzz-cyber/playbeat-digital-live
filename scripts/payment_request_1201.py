#!/usr/bin/env python3
"""FOLLOW-UP 2 — PAYMENT INSTRUCTIONS to PB-L-0051 MFD Services (Muhammad Ehsan, CEO) — 2026-12-01.
Owner go: IM session 2026-12-01 10:18 +08 — 'get the one's with the offered values and
proceed'. The offered values = the 2 ledger invoices in status 'offered': PB-20261129-001
$6,400 (PB-SVC-BW-PORTAL) + PB-20261129-002 $3,100 (PB-SVC-BW-CMS). Proceed = advance the
thread from quotation+nudge to the concrete payment step (close-kit section 1 terms,
verbatim numbers, no discounts, no new references).
Thread chain: In-Reply-To = 11-30 nudge MID; References = Ehsan original + quotation
reply + nudge. Truth rules: ledger untouched (both stay 'offered' until on-chain
verification); revenue $0.00; credentials never printed; outbound cap checked (4 -> 5)."""
import csv
import ssl
from datetime import datetime, timezone
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
import smtplib

BASE = "/home/z/my-project"
CRM = f"{BASE}/download/playbeat-sales-crm.csv"
CREDS = f"{BASE}/scripts/spacemail_smtp_sales.txt"
DRAFT_MD = f"{BASE}/download/outreach-drafts/reply-drafts/email-payment-instructions-ehsan-20261201.md"
SENTLOG_1201 = f"{BASE}/download/outreach-drafts/sent-log-2026-12-01.md"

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
NUDGE_MSGID = "<179603546326.1457.17949859870306080112@playbeat.digital>"
SUBJECT = "RE: A gated client portal for your audit and consultancy engagements"

BODY = """Dear Mr. Ehsan,

Following up on the quotation (2026-11-29) and the summary we sent yesterday. To make the next step simple for MFD's onboarding, here are the exact payment details - everything is ready on our side, and delivery starts the moment the transfer verifies on-chain.

Payment - USDT (TRC-20 only):

- Official PlayBeat wallet (TRON): TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59
- Please use the TRC-20 network only for this address.
- Package A - Custom Multi-page Business Portal: exactly USD 6,400, ref PB-20261129-001
- Package B - Enterprise Company Website + Admin CMS: exactly USD 3,100, ref PB-20261129-002

Practical notes:

1. Send each package as its own transfer with the exact amount above - the matching amount is how we identify each transaction on-chain. If your side prefers a single combined transfer, reply and we will issue one consolidated reference for the full USD 9,500 instead.
2. If your exchange or wallet supports a reference/memo field, include the package reference; it is optional - the exact amount is what we match on.
3. After sending, reply with the transaction hash (TXID) of each transfer. We verify on-chain (15+ TRON confirmations, transaction status SUCCESS) and delivery starts immediately after: Portal package 3-4 weeks from kickoff, CMS package 2-3 weeks.
4. You can watch the wallet here: https://tronscan.org/#/address/TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59

If anything in the quotation needs adjusting before payment - scope, the split of packages, or paperwork for your vendor panel - tell me and we will sort it the same day. The 15-minute walkthrough offer also stands.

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
msg["In-Reply-To"] = NUDGE_MSGID
msg["References"] = f"{THEIR_MSGID} {OUR_QUOTE_MSGID} {NUDGE_MSGID}"
msg.set_content(BODY)

now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")

# --- 1. archive the draft BEFORE sending (audit trail) ---
with open(DRAFT_MD, "w", encoding="utf-8") as f:
    f.write("# Email payment instructions — Muhammad Ehsan (MFD Solution Services) — 2026-12-01\n\n")
    f.write(f"Owner go: IM session 2026-12-01 ~10:18 +08 — 'get the one's with the offered values ")
    f.write("and proceed'. The offered values = the 2 ledger invoices in status 'offered': ")
    f.write("PB-20261129-001 $6,400 (PB-SVC-BW-PORTAL) + PB-20261129-002 $3,100 (PB-SVC-BW-CMS). ")
    f.write("Proceed = advance the thread to the concrete payment step. Terms per close-kit ")
    f.write("section 1 verbatim: wallet, TRC-20-only, exact-amount matching, 15+ confirmations ")
    f.write("delivery trigger. No new pricing, no discounts, no new references (a consolidated ")
    f.write("reference would be issued only if Ehsan requests a single combined transfer).\n\n")
    f.write(f"- To: {TO}\n- From: sales@playbeat.digital (PlayBeat Digital)\n")
    f.write(f"- Subject: {SUBJECT}\n- In-Reply-To: {NUDGE_MSGID}\n\n")
    f.write(f"```text\n{BODY}```\n")
print(f"draft saved -> {DRAFT_MD}")

# --- 2. send ---
smtp = smtplib.SMTP_SSL(creds["SMTP_HOST"], int(creds["SMTP_PORT_SSL"]), timeout=25,
                        context=ssl.create_default_context())
code, resp = smtp.login(creds["SMTP_USER"], creds["SMTP_PASS"])
assert 200 <= code <= 399, f"login refused: {code}"
print(f"AUTH OK (code {code})")
smtp.send_message(msg)
mid = msg["Message-ID"]
print(f"SENT payment instructions -> {TO}  [{mid}]")
smtp.quit()

# --- 3. CRM note append (status stays Qualified; next follow-up 12-02 -> 12-03, +2d cadence) ---
with open(CRM, newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    fields = reader.fieldnames
    rows = list(reader)
for row in rows:
    if row["leadId"] == "PB-L-0051":
        row["nextFollowUp"] = "2026-12-03"
        row["notes"] = (row["notes"] +
            f" | PAYMENT INSTRUCTIONS SENT 2026-12-01 ~{now_utc[11:16]} UTC to {TO} [{mid}] "
            "on owner go ('get the one's with the offered values and proceed', IM 2026-12-01). "
            "Content: exact USDT TRC-20 payment step per close-kit — official wallet "
            "TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59, TRC-20 network only, Package A exactly $6,400 "
            "ref PB-20261129-001 / Package B exactly $3,100 ref PB-20261129-002 (one transfer "
            "per package; consolidated $9,500 reference offered if they prefer one transfer), "
            "TXID reply requested, on-chain verify gate 15+ confirmations = delivery start, "
            "tronscan wallet link, walkthrough offer stands. No new pricing, no discounts. "
            "Status stays Qualified. Next follow-up 2026-12-03. Revenue still $0.00 until "
            "on-chain USDT verification.")
        break
with open(CRM, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader(); w.writerows(rows)
print("CRM: PB-L-0051 note appended, nextFollowUp -> 2026-12-03")

# --- 4. sent-log 2026-12-01: FOLLOW-UP 2 section + outbound counter 4 -> 5 ---
with open(SENTLOG_1201, encoding="utf-8") as f:
    log = f.read()
old_total = ("Outbound total 2026-12-01: 4 (cap 40–60). CRM: 4 leads -> Contacted, "
             "follow-up 1 due 2026-12-05.")
new_block = f"""## FOLLOW-UP 2 — PB-L-0051 MFD Services (Ehsan) — payment instructions — 2026-12-01 ~{now_utc[11:16]} UTC

Owner go: IM session 2026-12-01 ~10:18 +08 — 'get the one's with the offered values and proceed' — the offered values being the 2 ledger invoices in 'offered' status (PB-20261129-001 $6,400 + PB-20261129-002 $3,100). Pre-send inbox re-check: 14 messages, no reply from Ehsan since the 11-30 nudge. Thread continuity: same subject, In-Reply-To/References chained to the 11-30 nudge and the 11-29 quotation reply. Content = concrete payment step per close-kit §1 (wallet TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59, TRC-20 only, exact amounts per reference, one-transfer-per-package guidance with consolidated-$9,500 option, TXID reply request, 15+ confirmations = delivery start, tronscan link). No new pricing, no discounts, no new references issued. Draft archived at outreach-drafts/reply-drafts/email-payment-instructions-ehsan-20261201.md.

| # | Lead | Recipient | Content | Result | Message-ID |
| --- | --- | --- | --- | --- | --- |
| 1 | PB-L-0051 | {TO} | USDT TRC-20 payment instructions: wallet + refs PB-20261129-001 ($6,400) / PB-20261129-002 ($3,100), TXID reply request, delivery-on-verification terms | SENT (owner go) | {mid} |

"""
if old_total in log:
    log = log.replace(old_total,
        new_block + "Outbound total 2026-12-01: 5 (cap 40–60; 4 dispatch-5 first-touches + 1 MFD payment-instructions follow-up). CRM: 4 dispatch-5 leads -> Contacted (follow-up 1 due 2026-12-05); PB-L-0051 stays Qualified, nextFollowUp -> 2026-12-03. Ledger: 2 invoices stay 'offered' (MFD $9,500) until a ledger-matched USDT TRC-20 payment clears 15+ confirmations with explorer hash + official /api/payments/usdt/verify go. Revenue: $0.00 verified. Money path now: MFD $9,500 payment (instructions out 12-01 10:xx +08) — watch 3x daily.")
else:
    log = log.rstrip() + "\n\n" + new_block + "Outbound total 2026-12-01: 5 (cap 40–60).\n"
with open(SENTLOG_1201, "w", encoding="utf-8") as f:
    f.write(log)
print("sent-log 2026-12-01 updated (FOLLOW-UP 2 + counter 5)")
