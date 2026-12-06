#!/usr/bin/env python3
"""WhatsApp follow-up to Muhammad Ehsan (PB-L-0051) — honest handoff after the
owner approved WhatsApp contact (2026-11-29).

Finding (verified this hour): the WhatsApp Business Cloud API rail is DOWN —
both stored Meta tokens are dead (190 / 2500) and the live worker KV has no
WABA + Phone Number ID (status probe: connected=False). No autonomous send is
possible, and none will be simulated.

What this records instead:
 1. The approved follow-up message text + one-click wa.me deep link (pre-filled,
    opens WhatsApp chat with Ehsan's +966 54 865 6146 from the owner's phone).
 2. CRM note append (PB-L-0051): WhatsApp approved, API rail down, handoff ready.
 3. sent-log OPS line + daily report ADDENDUM 4.
No SENT status is recorded anywhere unless the owner confirms pressing send
or a live API send succeeds with a returned WhatsApp message id."""
import json
import os
import urllib.parse

BASE = "/home/z/my-project"
CRM = f"{BASE}/download/playbeat-sales-crm.csv"
SENTLOG_MD = f"{BASE}/download/outreach-drafts/sent-log-2026-11-29.md"
REPORT = f"{BASE}/download/sales-reports/report-2026-11-29.md"
DRAFT = f"{BASE}/download/outreach-drafts/reply-drafts/whatsapp-followup-ehsan-20261129.md"

EHSAN_WA = "966548656146"  # +966 548 656146 — from Ehsan's own email signature

MSG = (
    "Dear Mr. Ehsan, PlayBeat Digital here (sales@playbeat.digital). "
    "Following up on the formal quotation we emailed you earlier today: "
    "Package A gated client portal USD 6,400 (ref PB-20261129-001) and "
    "Package B company website + admin CMS USD 3,100 (ref PB-20261129-002). "
    "Happy to walk you through the portal live for 15 minutes this week. "
    "And if a per-client white-label or monthly-retainer structure fits your "
    "vendor panel better than the one-time licenses, we can scope that on the "
    "same call. Thank you. playbeat.digital"
)

WAME = f"https://wa.me/{EHSAN_WA}?text={urllib.parse.quote(MSG)}"

# ---------- 1) draft file ----------
os.makedirs(os.path.dirname(DRAFT), exist_ok=True)
with open(DRAFT, "w", encoding="utf-8") as f:
    f.write("# WhatsApp follow-up — Muhammad Ehsan (MFD Solution Services) — 2026-11-29\n\n")
    f.write("Owner approved WhatsApp contact on 2026-11-29. **API rail status (verified live):**\n")
    f.write("Meta WhatsApp Cloud API is DOWN — stored tokens dead (error 190 session invalid / 2500 not active), ")
    f.write("live worker KV has `connected: False`, no WABA / Phone Number ID configured. ")
    f.write("No autonomous send possible; nothing was sent by the agent and no SENT status is recorded.\n\n")
    f.write("## Ready-to-send message (one click)\n\n")
    f.write(f"Open in WhatsApp (chat with +966 548 656146, message pre-filled): [wa.me/{EHSAN_WA}]({WAME})\n\n")
    f.write("## Message text\n\n")
    f.write("> " + MSG + "\n\n")
    f.write("## To re-enable the autonomous API rail (owner, ~5 min in Meta Business Suite)\n\n")
    f.write("1. Business Settings -> Users -> System users: create/select a system user, generate a token with ")
    f.write("**whatsapp_business_messaging** + **business_management** scopes (never expires if assets assigned).\n")
    f.write("2. Accounts -> WhatsApp accounts: assign the WABA to that system user.\n")
    f.write("3. WhatsApp Manager -> API Setup: copy the **Phone Number ID**.\n")
    f.write("4. PlayBeat admin panel -> Integrations > Meta: paste the token and the Phone Number ID ")
    f.write("(or PATCH /api/admin/meta/config). The worker's /api/admin/meta/whatsapp/send goes live immediately.\n\n")
    f.write("Truth note: this file documents a PREPARED handoff, not a sent message. Revenue basis unchanged: $0.00 ")
    f.write("until a ledger-matched USDT TRC-20 payment verifies on-chain.\n")
print(f"draft written: {DRAFT}")

# ---------- 2) CRM note ----------
import csv
with open(CRM, newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    fields = reader.fieldnames
    rows = list(reader)
for row in rows:
    if row["leadId"] == "PB-L-0051":
        row["notes"] = (row["notes"] +
            " | WHATSAPP FOLLOW-UP APPROVED by owner 2026-11-29 (~09:20 UTC). Agent verified the "
            "Meta WhatsApp Cloud API rail live: connected=False, no WABA/Phone Number ID in worker KV, "
            "both stored Meta tokens dead (190/2500) — NO message sent by agent, none simulated. "
            "One-click wa.me handoff with pre-filled quotation follow-up prepared at "
            "download/outreach-drafts/reply-drafts/whatsapp-followup-ehsan-20261129.md for the owner's "
            "own WhatsApp Business number (+92 319 9980011 / +92 334 1079333). SENT status only after "
            "owner confirms send or live API returns a WhatsApp message id.")
        break
with open(CRM, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader(); w.writerows(rows)
print("CRM: PB-L-0051 note appended (no status change)")

# ---------- 3) sent-log OPS line ----------
with open(SENTLOG_MD, "a", encoding="utf-8") as f:
    f.write("\n---\n\n")
    f.write("## OPS / WHATSAPP RAIL CHECK — 2026-11-29 ~09:20 UTC\n\n")
    f.write("Owner approved WhatsApp follow-up to PB-L-0051 (Ehsan). Live probe result: Meta WhatsApp ")
    f.write("Cloud API DOWN — tokens dead (190/2500), worker KV `connected: false`, no WABA/Phone Number ID. ")
    f.write("Agent did NOT send (nothing simulated). One-click wa.me handoff prepared for the owner's own ")
    f.write("WhatsApp Business number: `download/outreach-drafts/reply-drafts/whatsapp-followup-ehsan-20261129.md`. ")
    f.write("Fix steps for the owner are in that file. No SENT entries added.\n")
print("sent-log OPS line appended")

# ---------- 4) report ADDENDUM 4 ----------
with open(REPORT, "a", encoding="utf-8") as f:
    f.write("\n\n---\n\n## ADDENDUM 4 — WhatsApp follow-up approved; rail verified DOWN — 2026-11-29 ~09:20 UTC\n\n")
    f.write("Owner approved contacting PB-L-0051 (Muhammad Ehsan) via WhatsApp. Before any send the agent ")
    f.write("verified the rail end-to-end and found it non-functional: both stored Meta tokens fail validation ")
    f.write("(error 190 'session invalid — user logged out'; 2500 'not an active access token'), and the live ")
    f.write("worker's /api/admin/meta/whatsapp returns `connected: false` with no WABA or Phone Number ID in KV. ")
    f.write("Per the truth rules no message was sent and no SENT status was recorded.\n\n")
    f.write("**Delivered instead:** one-click wa.me handoff (pre-filled quotation follow-up to +966 548 656146) ")
    f.write("at `download/outreach-drafts/reply-drafts/whatsapp-followup-ehsan-20261129.md`, plus the 4-step ")
    f.write("owner fix (system-user token with whatsapp_business_messaging, WABA asset assignment, Phone Number ")
    f.write("ID, paste into Integrations > Meta). CRM PB-L-0051 remains Qualified, follow-up due 2026-12-01. ")
    f.write("Pipeline and revenue truth unchanged: 1 Qualified, $9,500 offered, **$0.00 verified**.\n")
print("report ADDENDUM 4 appended")
print(f"\nwa.me link (first 90 chars): {WAME[:90]}...")
