#!/usr/bin/env python3
"""Bounce watch for dispatch 2: poll INBOX, flag any NEW bounce/reply since the
12-message baseline (8 dispatch-1 bounces + 1 crdixx DSN + 1 welcome + 2 self-tests).
Read-only. Never prints credentials."""
import imaplib
import re
import ssl
import sys
import time

CREDS = "/home/z/my-project/scripts/spacemail_smtp_sales.txt"
c = {}
for line in open(CREDS, encoding="utf-8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        c[k.strip()] = v.strip()

BASELINE = 12  # 8 d1 bounces + 1 crdixx DSN + 1 welcome + 2 self-tests
host, user, pw = c["SMTP_HOST"], c["SMTP_USER"], c["SMTP_PASS"]
M = imaplib.IMAP4_SSL(host, 993, ssl_context=ssl.create_default_context())
M.login(user, pw)
M.select("INBOX", readonly=True)
typ, d = M.search(None, "ALL")
ids = d[0].split()
n = len(ids)
print(f"INBOX total: {n} (baseline was {BASELINE})")
new = max(0, n - BASELINE)
print(f"new since baseline: {new}")

bounces = 0
shown = 0
for i in reversed(ids):
    typ, md = M.fetch(i, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])")
    raw = md[0][1].decode(errors="replace") if md and md[0] and md[0][1] else ""
    lines = [l.strip() for l in raw.splitlines() if l.strip()]
    frm = next((l for l in lines if l.lower().startswith("from:")), "")[5:].strip()
    sub = next((l for l in lines if l.lower().startswith("subject:")), "")[8:].strip()
    dt = next((l for l in lines if l.lower().startswith("date:")), "")[5:].strip()[:25]
    low = (frm + " " + sub).lower()
    is_bounce = ("mailer-daemon" in low or "postmaster" in low or
                 "delivery status" in low or "undeliver" in low or "failure" in low)
    if shown < new or is_bounce:
        tag = "[BOUNCE]" if is_bounce else "[mail   ]"
        print(f"  {tag} {dt} | {frm[:44]:44} | {sub[:52]}")
    if is_bounce:
        bounces += 1
    shown += 1
    if shown >= 20:
        break
print(f"bounce-flagged among newest {min(shown, 20)}: {bounces}")
M.logout()
