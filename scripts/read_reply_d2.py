#!/usr/bin/env python3
"""Fetch the Discovery Summer reply (read-only) and print headers + body snippet
so it can be classified (autoresponder vs human) and logged. Never credentials."""
import imaplib
import re
import ssl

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
for i in reversed(d[0].split()):
    typ, md = M.fetch(i, "(BODY.PEEK[])")
    raw = md[0][1]
    try:
        raw = raw.decode(errors="replace")
    except Exception:
        continue
    if "discoverysummer.com" in raw.lower()[:4000] and ("Re:" in raw[:2000] or "re:" in raw[:2000]):
        hdr = raw.split("\r\n\r\n")[0] if "\r\n\r\n" in raw else raw.split("\n\n")[0]
        body = raw[len(hdr):].strip()
        print("=== HEADERS ===")
        for h in ("From:", "To:", "Subject:", "Date:", "Auto-Submitted:", "X-Autoreply:",
                  "X-Autorespond:", "Precedence:", "List-Unsubscribe:", "Message-ID:",
                  "In-Reply-To:", "References:"):
            m = re.search(rf"^{h}\s*(.+)$", hdr, re.M | re.I)
            if m:
                print(f"{h} {re.sub(chr(10), ' ', m.group(1))[:180]}")
        print("\n=== BODY (first 1200 chars) ===")
        print(re.sub(r"\n{3,}", "\n\n", body)[:1200])
        break
M.logout()
