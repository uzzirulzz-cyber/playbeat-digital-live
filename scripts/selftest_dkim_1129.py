#!/usr/bin/env python3
"""DKIM/SPF self-test: send one message from sales@ to sales@ (touches no lead),
wait, then read it back via IMAP and print the authentication headers.
Reveals: whether SpaceMail DKIM-signs (and selector), whether SPF passes under
the new record, and the envelope return-path domain. Never prints credentials."""
import imaplib
import re
import smtplib
import ssl
import time
from email.message import EmailMessage
from email.utils import formatdate, make_msgid

CREDS = "/home/z/my-project/scripts/spacemail_smtp_sales.txt"
c = {}
for line in open(CREDS, encoding="utf-8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        c[k.strip()] = v.strip()

host, user, pw = c["SMTP_HOST"], c["SMTP_USER"], c["SMTP_PASS"]
ctx = ssl.create_default_context()

# --- send self-test ---
msg = EmailMessage()
msg["From"] = f"{c['FROM_NAME']} <{c['FROM_ADDR']}>"
msg["To"] = c["FROM_ADDR"]
msg["Subject"] = "DKIM/SPF transport self-test 2026-11-29 — internal, no action needed"
msg["Date"] = formatdate(localtime=False)
msg["Message-ID"] = make_msgid(domain="playbeat.digital")
msg.set_content("Internal infrastructure self-test message. Safe to ignore/delete.\n")
with smtplib.SMTP_SSL(host, 465, context=ctx, timeout=25) as s:
    s.login(user, pw)
    s.send_message(msg)
mid = msg["Message-ID"]
print(f"self-test sent, Message-ID {mid}")

# --- wait, then read back ---
time.sleep(50)
M = imaplib.IMAP4_SSL(host, 993, ssl_context=ctx)
M.login(user, pw)
M.select("INBOX", readonly=True)
typ, d = M.search(None, "ALL")
found = None
for i in reversed(d[0].split()):
    typ, md = M.fetch(i, "(BODY.PEEK[HEADER])")
    hdr = md[0][1].decode(errors="replace")
    if mid in hdr:
        found = (i, hdr)
        break
if not found:
    print("self-test message NOT yet visible in INBOX (delivery delay?)")
else:
    i, hdr = found
    print("\n=== Authentication-Results / DKIM / Return-Path ===")
    keep = ("Authentication-Results", "DKIM-Signature", "Return-Path", "Received-SPF",
            "Received:", "From:", "ARC-")
    for block in re.split(r"\n(?=[A-Za-z-]+:)", hdr):
        first = block.strip().split(":", 1)[0].strip().lower()
        if any(block.strip().lower().startswith(k.lower()) for k in keep):
            compact = re.sub(r"\s+", " ", block.strip())
            print(compact[:400])
            print("---")
    print("\n=== quick verdicts ===")
    print("DKIM-Signature present:", "DKIM-Signature" in hdr)
    m = re.search(r"DKIM-Signature:.*?\bs=([^;\s]+)", hdr, re.S | re.I)
    print("selector s=:", m.group(1) if m else "(none)")
    m = re.search(r"DKIM-Signature:.*?\bd=([^;\s]+)", hdr, re.S | re.I)
    print("domain d=:", m.group(1) if m else "(none)")
    m = re.search(r"spf=(\w+)", hdr, re.I)
    print("inbound spf verdict:", m.group(1) if m else "(no header)")
    m = re.search(r"dkim=(\w+)", hdr, re.I)
    print("inbound dkim verdict:", m.group(1) if m else "(no header)")
    m = re.search(r"Return-Path:\s*<([^>]+)>", hdr, re.I)
    print("envelope return-path:", m.group(1) if m else "(none)")
M.logout()
