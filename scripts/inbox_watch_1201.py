#!/usr/bin/env python3
"""Inbox watch 2026-12-01 (cron 03:00 +08) — read-only IMAP sweep of
sales@playbeat.digital INBOX (mail.spacemail.com:993 SSL).

Baseline: 15 messages as of the 2026-12-05 11:00 +08 watch run, ALL
already triaged (the 14-message 2026-11-29 baseline + seq 15, the
PB-L-0032 Funded Trading Plus Freshdesk autoresponder of 2026-12-03
08:17 UTC, triaged 2026-12-05: CRM-noted, stage stays Contacted,
never replied to). Any message with IMAP seq > 15 is NEW and gets
full header+body triage output here.

Read-only: BODY.PEEK only, no flag changes, no sends. Never prints
credentials. Output is verbose ONLY for new messages.
"""
import imaplib
import email
import re
import ssl
from email.header import decode_header, make_header
from email.utils import parsedate_to_datetime

CREDS = "/home/z/my-project/scripts/spacemail_smtp_sales.txt"
BASELINE_SEQ = 15

c = {}
for line in open(CREDS, encoding="utf-8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        c[k.strip()] = v.strip()

M = imaplib.IMAP4_SSL(c["SMTP_HOST"], 993, ssl_context=ssl.create_default_context())
M.login(c["SMTP_USER"], c["SMTP_PASS"])
M.select("INBOX", readonly=True)
typ, d = M.search(None, "ALL")
ids = d[0].split()
print(f"INBOX total: {len(ids)} messages (baseline {BASELINE_SEQ})\n")


def hdr(msg, name):
    v = msg.get(name, "")
    try:
        return str(make_header(decode_header(v)))
    except Exception:
        return v


def walk_text(msg, depth=0):
    """Return (plain_text, dsn_lines, report_type)."""
    plain, dsn, rtype = [], [], None
    if msg.get_content_type() == "multipart/report":
        rtype = msg.get_param("report-type", "")
    for p in msg.walk():
        ct = p.get_content_type()
        if ct == "message/delivery-status":
            try:
                raw = p.get_payload(decode=True)
                if raw:
                    dsn.append(raw.decode("utf-8", errors="replace"))
            except Exception:
                pass
        elif ct in ("text/plain", "text/html"):
            try:
                payload = p.get_payload(decode=True)
                charset = p.get_content_charset() or "utf-8"
                plain.append(payload.decode(charset, errors="replace"))
            except Exception:
                pass
    return "\n".join(plain), "\n".join(dsn), rtype


rows = []
for i in ids:
    typ, md = M.fetch(i, "(BODY.PEEK[] FLAGS)")
    flags = ""
    raw = None
    for item in md:
        if isinstance(item, tuple):
            raw = item[1]
            flags = item[0].decode(errors="replace")
    if raw is None:
        continue
    msg = email.message_from_bytes(raw)
    rows.append((int(i.decode()), flags, msg))

print("== INDEX (oldest -> newest) ==")
for seq, flags, msg in rows:
    seen = "\\Seen" in flags
    frm = hdr(msg, "From")
    subj = hdr(msg, "Subject")
    date = hdr(msg, "Date")
    tag = "BASELINE" if seq <= BASELINE_SEQ else "*** NEW ***"
    print(f"#{seq:<3} {'SEEN' if seen else 'UNSE'} | {date[:31]} | {frm[:44]} | {subj[:58]} | {tag}")

new = [r for r in rows if r[0] > BASELINE_SEQ]
print(f"\n== NEW MESSAGES (seq > {BASELINE_SEQ}): {len(new)} ==")

for seq, flags, msg in new:
    print("=" * 78)
    print(f"#{seq}  From: {hdr(msg, 'From')}")
    print(f"     To: {hdr(msg, 'To')}")
    print(f"     Subject: {hdr(msg, 'Subject')}")
    print(f"     Date: {hdr(msg, 'Date')}")
    for h in ("Message-ID", "In-Reply-To", "References", "Auto-Submitted",
              "X-Autoresponse", "X-Autoreply", "X-Autorespond",
              "Precedence", "Return-Path"):
        if msg.get(h):
            print(f"     {h}: {msg.get(h)[:160]}")
    try:
        dt = parsedate_to_datetime(hdr(msg, "Date"))
        print(f"     parsed UTC: {dt.astimezone(tz=None).isoformat() if False else dt}")
    except Exception:
        pass
    body, dsn, rtype = walk_text(msg)
    if rtype:
        print(f"     CONTENT: multipart/report report-type={rtype}")
    if dsn:
        print("-" * 78)
        print("DELIVERY-STATUS PART:")
        print(dsn[:3000])
    txt = body if body.strip() else "(empty body)"
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = re.sub(r"[ \t]{2,}", " ", txt)
    txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
    print("-" * 78)
    print("BODY:")
    print(txt[:4000])
    print()

if not new:
    print("(no messages beyond the 14-message baseline — inbox unchanged)")
M.logout()
