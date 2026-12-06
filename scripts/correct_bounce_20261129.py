#!/usr/bin/env python3
"""CORRECTION pass for the 2026-11-29 dispatch: all 7 messages bounced (DMARC).
Revert CRM leads to Researched with bounce notes, re-mark drafts/README honestly."""
import csv, re

BASE = "/home/z/my-project"
CRM = f"{BASE}/download/playbeat-sales-crm.csv"
D = f"{BASE}/download/outreach-drafts"

# original nextFollowUp values (per README queue + morning cycle dump)
ORIGINAL_DUE = {
    "PB-L-0001": "2026-11-25",
    "PB-L-0032": "2026-11-29",
    "PB-L-0005": "2026-11-26",
    "PB-L-0012": "2026-11-26",
    "PB-L-0009": "2026-11-26",
    "PB-L-0023": "2026-11-28",
    "PB-L-0033": "2026-11-29",
}
BOUNCE_NOTE = (" | CORRECTION 2026-11-29: message submitted via SpaceMail SMTP and accepted at submission, "
               "but BOUNCED by the recipient with 550 5.7.26/5.7.509 (sending domain playbeat.digital does not "
               "pass DMARC: SPF record is 'v=spf1 -all' and no DKIM key published; DMARC p=reject; adkim=s; "
               "aspf=s) — NOT delivered, nobody was reached. Lead reverted to Researched; prior SENT note "
               "superseded. Do NOT re-send until DNS fixed (DKIM key from SpaceMail + SPF authorization); "
               "re-dispatch only on owner go after re-verification.")

# --- CRM revert ---
with open(CRM, newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    fields = reader.fieldnames
    rows = list(reader)
n = 0
for row in rows:
    if row["leadId"] in ORIGINAL_DUE and row["status"] == "Contacted":
        row["status"] = "Researched"
        row["lastContacted"] = ""
        row["nextFollowUp"] = ORIGINAL_DUE[row["leadId"]]
        row["notes"] = row["notes"] + BOUNCE_NOTE
        n += 1
with open(CRM, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader(); w.writerows(rows)
print(f"CRM: reverted {n} leads to Researched with bounce notes")

# --- draft banners: SENT -> BOUNCED ---
SENT_FILES = [
    "2026-11-25_PB-L-0001_BARNES-Dubai_first-touch.md",
    "2026-11-29_PB-L-0032_Funded-Trading-Plus_first-touch.md",
    "2026-11-27_PB-L-0005_Provident-Estate_first-touch.md",
    "2026-11-27_PB-L-0012_Digital-Nexa_first-touch.md",
    "2026-11-27_PB-L-0009_Discovery-Summer_first-touch.md",
    "2026-11-28_PB-L-0023_Leads-Dubai_first-touch.md",
    "2026-11-29_PB-L-0033_IBT_first-touch.md",
]
for f in SENT_FILES:
    p = f"{D}/{f}"
    t = open(p, encoding="utf-8").read()
    t = t.replace("**Status: SENT 2026-11-29 — dispatched via sales@playbeat.digital (SpaceMail SMTP, mail.spacemail.com:465, TLS).",
                  "**Status: SUBMITTED 2026-11-29 via sales@playbeat.digital (SpaceMail SMTP) — BOUNCED, 0 delivered "
                  "(550 5.7.26/5.7.509: playbeat.digital fails its own DMARC — SPF 'v=spf1 -all', no DKIM key published). "
                  "Lead reverted to Researched. Re-send only after DNS fix (DKIM from SpaceMail + SPF). Prior note:")
    t = t.replace("**SENT 2026-11-29 via sales@playbeat.digital (SpaceMail SMTP, mail.spacemail.com:465, TLS); logged 'Contacted' in the CRM; follow-up 1 due 2026-12-03.**",
                  "**SUBMITTED 2026-11-29 via sales@playbeat.digital — BOUNCED, 0 delivered (550 5.7.26/5.7.509: playbeat.digital fails its own DMARC — SPF 'v=spf1 -all', no DKIM key published). Lead reverted to Researched. Re-send only after DNS fix.**")
    open(p, "w", encoding="utf-8").write(t)
    assert "BOUNCED" in t
    print(f"banner corrected: {f}")

# --- README corrections ---
p = f"{D}/README.md"
t = open(p, encoding="utf-8").read()
t = t.replace("# Outreach drafts queue — updated 2026-11-29 (first dispatch: 7 SENT, 5 queued)",
              "# Outreach drafts queue — updated 2026-11-29 (7 submitted, 0 delivered — all bounced on DMARC; 5 queued)")
t = t.replace("**DISPATCH LIVE 2026-11-29.** The owner removed the email blocker and supplied the SpaceMail",
              "**DISPATCH ATTEMPTED 2026-11-29 — ALL 7 BOUNCED (DMARC). CORRECTION of the earlier '7 SENT' note.** "
              "Every message was accepted at submission by SpaceMail (mail.spacemail.com:465, TLS) but rejected "
              "asynchronously by the recipients: 550 5.7.26 / 5.7.509 — 'sending domain playbeat.digital does not "
              "pass DMARC verification'. Root cause is DNS, verified live 2026-11-29: SPF = 'v=spf1 -all' (no server "
              "authorized), DMARC = 'v=DMARC1; p=reject; sp=reject; adkim=s; aspf=s' (strict), DKIM selectors "
              "(default/s1/mail/spacemail) = empty 'p=' placeholders. Fix before any re-send:\n"
              "1. In the SpaceMail admin, enable DKIM signing for playbeat.digital and publish the provided key at\n"
              "   `<selector>._domainkey.playbeat.digital` (replacing the empty placeholder).\n"
              "2. Update SPF to authorize SpaceMail's sending hosts (e.g. 'v=spf1 include:spf.spacemail.com ~all' —\n"
              "   exact value per SpaceMail docs; also ask SpaceMail about a custom Return-Path/bounce domain, since\n"
              "   their envelope-from sits on bounces.jellyfish.systems and aspf=s requires alignment).\n"
              "3. The agent re-verifies DNS on request, then re-dispatches the same 7 drafts on the owner's go.\n"
              "Do NOT relax the DMARC p=reject policy to work around this.\n\n"
              "Prior addendum text: The owner removed the email blocker and supplied the SpaceMail")
t = t.replace("**DISPATCH LIVE 2026-11-29**", "**DISPATCH ATTEMPTED 2026-11-29 — ALL 7 BOUNCED (DMARC)**")
t = t.replace("The agent authenticated (code 235) and executed the FIRST DISPATCH on 2026-11-29: the 7\nemail-reachable drafts below were SENT — message-IDs in `sent-log-2026-11-29.md`, zero failures.",
              "The agent authenticated (code 235) and submitted the 7 email-reachable drafts on 2026-11-29 —\nmessage-IDs in `sent-log-2026-11-29.md` — but ALL SEVEN BOUNCED at the recipients (DMARC, see above):\n**0 delivered, 0 people reached.** CRM rows were reverted to `Researched`.")
t = t.replace("The 5 form/phone-channel drafts (White & Co, Living Learning English, Blue Guardian,\nKeystone Tutors, Growth Rhino) remain **NOT SENT** — website forms are not an automated\nagent channel; they need manual form submission or owner send. Their leads stay `Researched`.\nThe 7 sent leads are `Contacted` in the CRM with +4-day follow-ups scheduled 2026-12-03.",
              "All 57 leads are `Researched` in the CRM. The 5 form/phone-channel drafts (White & Co, Living Learning\nEnglish, Blue Guardian, Keystone Tutors, Growth Rhino) remain NOT SENT — website forms are not an\nautomated agent channel; they need manual form submission or owner send.")
t = t.replace("## Queue (7 SENT 2026-11-29 · 5 queued, in contact order)",
              "## Queue (7 submitted 2026-11-29, ALL BOUNCED on DMARC · 5 queued, in contact order)")
t = t.replace("**SENT 2026-11-29**", "**BOUNCED 2026-11-29 (DMARC)**")
open(p, "w", encoding="utf-8").write(t)
print("README corrected (SENT marks -> BOUNCED):", t.count("**BOUNCED 2026-11-29 (DMARC)**"), "rows")
