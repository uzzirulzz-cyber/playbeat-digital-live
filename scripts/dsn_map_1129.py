#!/usr/bin/env python3
"""Identify the newest bounce DSNs in sales@ INBOX (read-only): map each DSN to its
final recipient so the addendum count (9 vs 8 recorded) can be explained exactly.
Prints message metadata + Final-Recipient lines only. Never credentials."""
import imaplib
import ssl

CREDS = "/home/z/my-project/scripts/spacemail_smtp_sales.txt"
c = {}
for line in open(CREDS, encoding="utf-8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        c[k.strip()] = v.strip()

host, user, pw = c["SMTP_HOST"], c["SMTP_USER"], c["SMTP_PASS"]
M = imaplib.IMAP4_SSL(host, 993, ssl_context=ssl.create_default_context())
M.login(user, pw)
M.select("INBOX", readonly=True)
typ, d = M.search(None, "ALL")
ids = d[0].split()
print(f"total: {len(ids)}")
for i in reversed(ids):
    typ, md = M.fetch(i, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])")
    raw = md[0][1].decode(errors="replace") if md and md[0] and md[0][1] else ""
    lines = [l.strip() for l in raw.splitlines() if l.strip()]
    frm = next((l for l in lines if l.lower().startswith("from:")), "")[5:].strip()
    sub = next((l for l in lines if l.lower().startswith("subject:")), "")[8:].strip()
    dt = next((l for l in lines if l.lower().startswith("date:")), "")[5:].strip()[:25]
    # pull Final-Recipient / Diagnostic-Code from body of DSNs
    extra = ""
    low = (frm + " " + sub).lower()
    if "mailer-daemon" in low or "delivery status" in low:
        typ, bd = M.fetch(i, "(BODY.PEEK[TEXT])")
        body = bd[0][1].decode(errors="replace") if bd and bd[0] and bd[0][1] else ""
        fr = [l.strip() for l in body.splitlines()
              if l.strip().lower().startswith("final-recipient")]
        dc = [l.strip() for l in body.splitlines()
              if l.strip().lower().startswith("diagnostic-code")][:1]
        extra = " | ".join(fr[:1] + dc)
    print(f"- {dt} | {frm[:40]:40} | {sub[:44]:44} | {extra[:110]}")
M.logout()
