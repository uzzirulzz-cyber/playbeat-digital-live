#!/usr/bin/env python3
"""Inbox sweep 2026-11-29c — list every INBOX message (seq, flags, date, from,
subject) and dump full headers+body of messages received today that are NOT
from playbeat.digital itself. Read-only (BODY.PEEK), never prints credentials."""
import imaplib
import email
import re
import ssl
from email.header import decode_header, make_header
from email.utils import parsedate_to_datetime

CREDS = "/home/z/my-project/scripts/spacemail_smtp_sales.txt"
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
print(f"INBOX total: {len(ids)} messages\n")

def hdr(msg, name):
    v = msg.get(name, "")
    try:
        return str(make_header(decode_header(v)))
    except Exception:
        return v

def body_text(msg):
    parts = []
    if msg.is_multipart():
        for p in msg.walk():
            ct = p.get_content_type()
            if ct in ("text/plain", "text/html"):
                try:
                    payload = p.get_payload(decode=True)
                    charset = p.get_content_charset() or "utf-8"
                    parts.append(payload.decode(charset, errors="replace"))
                except Exception:
                    pass
            if parts and ct == "text/plain":
                break
    else:
        try:
            parts.append(msg.get_payload(decode=True).decode(
                msg.get_content_charset() or "utf-8", errors="replace"))
        except Exception:
            pass
    return "\n".join(parts)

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
    frm = hdr(msg, "From")
    subj = hdr(msg, "Subject")
    date = hdr(msg, "Date")
    rows.append((i.decode(), flags, date, frm, subj, msg))

print("== INDEX (oldest -> newest) ==")
for seq, flags, date, frm, subj, _ in rows:
    seen = "\\Seen" in flags
    print(f"#{seq:<3} {'SEEN' if seen else 'UNSE'} | {date[:31]} | {frm[:46]} | {subj[:70]}")

# Full dump: newest messages NOT from our own domain and NOT from the mailbox owner
print("\n== FULL DUMP (candidate client mails) ==")
shown = 0
for seq, flags, date, frm, subj, msg in reversed(rows):
    if "playbeat.digital" in frm.lower():
        continue
    try:
        dt = parsedate_to_datetime(date)
    except Exception:
        dt = None
    is_today = dt is not None and dt.strftime("%Y-%m-%d") == "2026-11-29"
    if not is_today:
        continue
    shown += 1
    print("=" * 78)
    print(f"#{seq}  From: {frm}")
    print(f"     To: {hdr(msg, 'To')}")
    print(f"     Subject: {subj}")
    print(f"     Date: {date}")
    for h in ("In-Reply-To", "References", "Message-ID", "Auto-Submitted",
              "X-Autoreply", "Precedence"):
        if msg.get(h):
            print(f"     {h}: {msg.get(h)[:150]}")
    print("-" * 78)
    body = body_text(msg)
    # strip html tags crudely if only html
    if "<html" in body.lower() and "<p" not in body.lower():
        pass
    body = re.sub(r"<[^>]+>", " ", body)
    body = re.sub(r"[ \t]{2,}", " ", body)
    body = re.sub(r"\n{3,}", "\n\n", body).strip()
    print(body[:2600])
    print()
if shown == 0:
    print("(no non-playbeat messages dated 2026-11-29)")
M.logout()
