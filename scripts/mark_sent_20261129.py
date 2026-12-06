#!/usr/bin/env python3
"""Mark the 7 dispatched drafts as SENT in their files and update the drafts README."""
import re

D = "/home/z/my-project/download/outreach-drafts"
SENT_FILES = [
    "2026-11-25_PB-L-0001_BARNES-Dubai_first-touch.md",
    "2026-11-29_PB-L-0032_Funded-Trading-Plus_first-touch.md",
    "2026-11-27_PB-L-0005_Provident-Estate_first-touch.md",
    "2026-11-27_PB-L-0012_Digital-Nexa_first-touch.md",
    "2026-11-27_PB-L-0009_Discovery-Summer_first-touch.md",
    "2026-11-28_PB-L-0023_Leads-Dubai_first-touch.md",
    "2026-11-29_PB-L-0033_IBT_first-touch.md",
]
NEW_STATUS = ("**Status: SENT 2026-11-29 — dispatched via sales@playbeat.digital "
              "(SpaceMail SMTP, mail.spacemail.com:465, TLS). Logged 'Contacted' in the CRM; "
              "follow-up 1 due 2026-12-03. Signed 'PlayBeat Digital' — the owner supplied no "
              "personal sender name, so no person is named. Prior status note:")

for f in SENT_FILES:
    p = f"{D}/{f}"
    t = open(p, encoding="utf-8").read()
    if f.endswith("BARNES-Dubai_first-touch.md"):
        t2 = t.replace("**READY TO SEND — still NOT SENT.**",
                       "**SENT 2026-11-29 via sales@playbeat.digital (SpaceMail SMTP, "
                       "mail.spacemail.com:465, TLS); logged 'Contacted' in the CRM; follow-up 1 "
                       "due 2026-12-03.**")
    else:
        t2 = t.replace("**Status: READY TO SEND — still NOT SENT.", NEW_STATUS)
    assert t2 != t, f"no banner replacement in {f}"
    open(p, "w", encoding="utf-8").write(t2)
    print(f"banner updated: {f}")

# --- README ---
p = f"{D}/README.md"
t = open(p, encoding="utf-8").read()

t = t.replace("# Outreach drafts queue — updated 2026-11-29 (12 drafts, channel approved)",
              "# Outreach drafts queue — updated 2026-11-29 (first dispatch: 7 SENT, 5 queued)")

old_block_start = t.index("**Still NOT SENT — dispatch transport pending.**")
old_block_end = t.index("Until one of those happens")
new_block = """**DISPATCH LIVE 2026-11-29.** The owner removed the email blocker and supplied the SpaceMail
SMTP connection for `sales@playbeat.digital` (host mail.spacemail.com:465 TLS / 587 STARTTLS).
The agent authenticated (code 235) and executed the FIRST DISPATCH on 2026-11-29: the 7
email-reachable drafts below were SENT — message-IDs in `sent-log-2026-11-29.md`, zero failures.
Signature used: 'PlayBeat Digital · sales@playbeat.digital · playbeat.digital' — the owner
supplied no personal sender name, so no person is named; draft files keep the `[Owner name]`
placeholder. Compliance note for the owner: playbeat.digital publishes no physical postal
address yet (CAN-SPAM requires one for commercial email) — add it before the next dispatch;
and rotate the mailbox password after the outreach period since it passed through chat.

"""
t = t[:old_block_start] + new_block + t[old_block_end:]
t = t.replace("Until one of those happens, every draft below stays **NOT SENT** and every lead stays\n`Researched` (Truth rules: no invented contacts).",
              "The 5 form/phone-channel drafts (White & Co, Living Learning English, Blue Guardian,\nKeystone Tutors, Growth Rhino) remain **NOT SENT** — website forms are not an automated\nagent channel; they need manual form submission or owner send. Their leads stay `Researched`.\nThe 7 sent leads are `Contacted` in the CRM with +4-day follow-ups scheduled 2026-12-03.")
t = t.replace("## Queue (12 drafts ready, in contact order)",
              "## Queue (7 SENT 2026-11-29 · 5 queued, in contact order)")

for lead, due_old in [
    ("PB-L-0001 · BARNES Dubai", "2026-11-25 (overdue)"),
    ("PB-L-0005 · Provident Estate", "2026-11-26 (overdue)"),
    ("PB-L-0012 · Digital Nexa", "2026-11-26 (overdue)"),
    ("PB-L-0009 · Discovery Summer", "2026-11-26 (overdue)"),
    ("PB-L-0023 · Leads Dubai", "2026-11-28"),
    ("PB-L-0032 · Funded Trading Plus", "2026-11-29"),
    ("PB-L-0033 · IBT", "2026-11-29"),
]:
    t = t.replace(f"| {lead} | ", f"| {lead} | ", 1)

# mark Due cells for the 7 sent rows (score cells differ per row; anchor on lead name)
for lead, due_old in [
    ("PB-L-0001 · BARNES Dubai", "2026-11-25 (overdue)"),
    ("PB-L-0005 · Provident Estate", "2026-11-26 (overdue)"),
    ("PB-L-0012 · Digital Nexa", "2026-11-26 (overdue)"),
    ("PB-L-0009 · Discovery Summer", "2026-11-26 (overdue)"),
    ("PB-L-0023 · Leads Dubai", "2026-11-28"),
    ("PB-L-0032 · Funded Trading Plus", "2026-11-29"),
    ("PB-L-0033 · IBT", "2026-11-29"),
]:
    pat = re.compile(r"(\| " + re.escape(lead) + r" \| \d+ \| )" + re.escape(due_old))
    t = pat.sub(r"\1**SENT 2026-11-29**", t)

t = t.replace("Next in queue (highest-scored due without drafts): PB-L-0047 CFE Marketing Services (66, due 11-30) ·",
              "Next to draft (highest-scored due without drafts): PB-L-0047 CFE Marketing Services (66, due 11-30) ·")

open(p, "w", encoding="utf-8").write(t)
print("README updated")
# sanity: all 7 rows marked
import sys
missing = [l for l, _ in [("PB-L-0001 · BARNES Dubai",0),("PB-L-0005 · Provident Estate",0),
    ("PB-L-0012 · Digital Nexa",0),("PB-L-0009 · Discovery Summer",0),("PB-L-0023 · Leads Dubai",0),
    ("PB-L-0032 · Funded Trading Plus",0),("PB-L-0033 · IBT",0)] if f"| {l} |" not in t or
    ("**SENT 2026-11-29**" not in t.split(f"| {l} |")[1].split("\n")[0])]
print("rows missing SENT mark:", missing if missing else "none")
