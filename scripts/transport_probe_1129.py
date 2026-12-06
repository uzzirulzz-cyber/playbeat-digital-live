#!/usr/bin/env python3
"""Harmless transport probe for sales@playbeat.digital (SpaceMail).
SMTP: connect -> EHLO -> AUTH -> NOOP only. NO message is sent.
IMAP: read-only scan of INBOX for bounce notices / replies.
Prints status codes and message metadata only — never credentials.
"""
import imaplib
import smtplib
import ssl

CREDS = "/home/z/my-project/scripts/spacemail_smtp_sales.txt"
c = {}
for line in open(CREDS, encoding="utf-8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        c[k.strip()] = v.strip()

host, user, pw = c["SMTP_HOST"], c["SMTP_USER"], c["SMTP_PASS"]
ctx = ssl.create_default_context()
auth_ok = False

# ---------- SMTP (no send) ----------
print(f"[SMTP] {host}:465 (implicit TLS) ...")
try:
    with smtplib.SMTP_SSL(host, 465, context=ctx, timeout=25) as s:
        print("  connected, greeting OK")
        try:
            s.login(user, pw)
            print("  AUTH OK (235)")
            auth_ok = True
        except smtplib.SMTPException as e:
            print(f"  AUTH FAILED: {type(e).__name__}: {e}")
        feats = ", ".join(sorted(s.esmtp_features)) or "(none reported)"
        print(f"  server features: {feats}")
except Exception as e:
    print(f"  465 failed ({type(e).__name__}: {e}); trying {host}:587 (STARTTLS) ...")
    try:
        with smtplib.SMTP(host, 587, timeout=25) as s:
            code, _ = s.starttls(context=ctx)
            print(f"  STARTTLS {code}")
            try:
                s.login(user, pw)
                print("  AUTH OK (235)")
                auth_ok = True
            except smtplib.SMTPException as e:
                print(f"  AUTH FAILED: {type(e).__name__}: {e}")
    except Exception as e2:
        print(f"  587 failed too: {type(e2).__name__}: {e2}")

# ---------- IMAP (read-only) ----------
print(f"[IMAP] {host}:993 (read-only INBOX scan) ...")
try:
    M = imaplib.IMAP4_SSL(host, 993, ssl_context=ctx)
    M.login(user, pw)
    typ, data = M.select("INBOX", readonly=True)
    n = int(data[0].decode() or 0)
    print(f"  login OK, INBOX total: {n}")
    typ, d = M.search(None, "ALL")
    ids = d[0].split()
    bounces = 0
    shown = 0
    for i in reversed(ids):  # newest first
        typ, md = M.fetch(i, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])")
        raw = md[0][1].decode(errors="replace") if md and md[0] and md[0][1] else ""
        lines = [l.strip() for l in raw.splitlines() if l.strip()]
        frm = next((l for l in lines if l.lower().startswith("from:")), "")[5:].strip()
        sub = next((l for l in lines if l.lower().startswith("subject:")), "")[8:].strip()
        dt = next((l for l in lines if l.lower().startswith("date:")), "")[5:].strip()[:22]
        low = (frm + " " + sub).lower()
        is_bounce = ("mailer-daemon" in low or "postmaster" in low
                     or "delivery status" in low or "undeliver" in low or "failure" in low)
        if is_bounce:
            bounces += 1
        print(f"  - {'[BOUNCE] ' if is_bounce else '[mail   ] '}{frm[:52]:52} | {sub[:58]}")
        shown += 1
        if shown >= 12:
            print("  ... (older messages truncated)")
            break
    print(f"  bounce/reply-flagged among newest {shown}: {bounces}")
    M.logout()
except Exception as e:
    print(f"  IMAP failed: {type(e).__name__}: {e}")

print("\nSUMMARY: SMTP auth " + ("WORKING" if auth_ok else "NOT WORKING")
      + " — no message sent (DNS root cause unchanged: v=spf1 -all / p=reject)")
