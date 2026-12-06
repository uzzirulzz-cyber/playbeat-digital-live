#!/usr/bin/env python3
"""Mark the 4 dispatch-3 drafts as SENT in their files."""
D = "/home/z/my-project/download/outreach-drafts"
OLD = ("**Status: READY TO SEND — still NOT SENT.** Channel APPROVED by the owner 2026-11-28: "
       "email domain, sender `sales@playbeat.digital`. Dispatch transport live (SpaceMail SMTP, "
       "verified 2026-11-29): agent send.")
NEW = ("**Status: SENT (DISPATCH 3) 2026-11-29 ~05:37 UTC via sales@playbeat.digital (SpaceMail "
       "SMTP, mail.spacemail.com:465 TLS) — accepted, 0 bounces; first touch; message-ID in "
       "sent-log 'DISPATCH 3' table. Lead marked Contacted; follow-up 1 due 2026-12-03. Signed "
       "'PlayBeat Digital' (owner supplied no personal sender name). Prior status: READY TO SEND "
       "(channel approved 2026-11-28).**")
FILES = [
    "2026-11-29_PB-L-0047_CFE-Marketing-Services_first-touch.md",
    "2026-11-29_PB-L-0048_Williams-Luxury-Homes_first-touch.md",
    "2026-11-29_PB-L-0049_DevsData_first-touch.md",
    "2026-11-29_PB-L-0022_REN-Real-Estate_first-touch.md",
]
for f in FILES:
    p = f"{D}/{f}"
    t = open(p, encoding="utf-8").read()
    assert OLD in t, f"banner not found in {f}"
    t2 = t.replace(OLD, NEW, 1)
    assert "SENT (DISPATCH 3)" in t2
    open(p, "w", encoding="utf-8").write(t2)
    print(f"banner updated: {f}")
print("done: 4 files marked SENT (dispatch 3)")
