#!/usr/bin/env python3
"""Mark the 7 dispatched drafts as SENT (dispatch 2) in their files, preserving
the dispatch-1 bounce history as prior note."""
D = "/home/z/my-project/download/outreach-drafts"

OLD_A = ("**SUBMITTED 2026-11-29 via sales@playbeat.digital — BOUNCED, 0 delivered "
         "(550 5.7.26/5.7.509: playbeat.digital fails its own DMARC — SPF 'v=spf1 -all', "
         "no DKIM key published). Lead reverted to Researched. Re-send only after DNS fix.**")
OLD_B = ("**Status: SUBMITTED 2026-11-29 via sales@playbeat.digital (SpaceMail SMTP) — "
         "BOUNCED, 0 delivered (550 5.7.26/5.7.509: playbeat.digital fails its own DMARC "
         "— SPF 'v=spf1 -all', no DKIM key published). Lead reverted to Researched. "
         "Re-send only after DNS fix (DKIM from SpaceMail + SPF). Prior note:")
NEW_A = ("**SENT (DISPATCH 2) 2026-11-29 ~05:05 UTC via sales@playbeat.digital (SpaceMail "
         "SMTP, mail.spacemail.com:465 TLS) — accepted, 0 bounces within 5 min (dispatch 1 "
         "rejected all 7 in <36 s), SPF pass + DMARC p=none verified by self-test; "
         "message-ID in sent-log 'DISPATCH 2' table. Lead marked Contacted; follow-up 1 due "
         "2026-12-03. Signed 'PlayBeat Digital' (owner supplied no personal sender name). "
         "Prior note (dispatch 1): " + OLD_A)
NEW_B = ("**Status: SENT (DISPATCH 2) 2026-11-29 ~05:05 UTC via sales@playbeat.digital "
         "(SpaceMail SMTP, mail.spacemail.com:465 TLS) — accepted, 0 bounces within 5 min "
         "(dispatch 1 rejected all 7 in <36 s), SPF pass + DMARC p=none verified by "
         "self-test; message-ID in sent-log 'DISPATCH 2' table. Lead marked Contacted; "
         "follow-up 1 due 2026-12-03. Signed 'PlayBeat Digital' (owner supplied no personal "
         "sender name). Prior note (dispatch 1 bounce): SUBMITTED 2026-11-29 via "
         "sales@playbeat.digital (SpaceMail SMTP) — BOUNCED, 0 delivered (550 5.7.26/5.7.509: "
         "playbeat.digital failed its pre-fix DMARC — SPF 'v=spf1 -all', no DKIM key "
         "published); reverted to Researched after that attempt. Earlier note:")

FILES = [
    "2026-11-25_PB-L-0001_BARNES-Dubai_first-touch.md",
    "2026-11-29_PB-L-0032_Funded-Trading-Plus_first-touch.md",
    "2026-11-27_PB-L-0005_Provident-Estate_first-touch.md",
    "2026-11-27_PB-L-0012_Digital-Nexa_first-touch.md",
    "2026-11-27_PB-L-0009_Discovery-Summer_first-touch.md",
    "2026-11-28_PB-L-0023_Leads-Dubai_first-touch.md",
    "2026-11-29_PB-L-0033_IBT_first-touch.md",
]
for f in FILES:
    p = f"{D}/{f}"
    t = open(p, encoding="utf-8").read()
    if OLD_B in t:
        t2 = t.replace(OLD_B, NEW_B, 1)
    elif OLD_A in t:
        t2 = t.replace(OLD_A, NEW_A, 1)
    else:
        raise SystemExit(f"no bounce banner found in {f}")
    assert "SENT (DISPATCH 2)" in t2
    open(p, "w", encoding="utf-8").write(t2)
    print(f"banner updated: {f}")
print("done: 7 files marked SENT (dispatch 2)")
