#!/usr/bin/env python3
"""Read-only folder listing + Sent-folder scan to attribute the crdixx@gmail.com bounce.
Prints folder names and Sent metadata only. Never credentials."""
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
typ, boxes = M.list()
print("folders:")
for b in boxes or []:
    print("  " + b.decode(errors="replace"))

for box in ("Sent", "Sent Items", "Sent Items ", '"Sent"'):
    try:
        typ, data = M.select(f'"{box}"', readonly=True)
        n = int(data[0].decode() or 0)
        print(f"\n[{box}] messages: {n}")
        typ, d = M.search(None, "ALL")
        for i in d[0].split():
            typ, md = M.fetch(i, "(BODY.PEEK[HEADER.FIELDS (TO SUBJECT DATE FROM)])")
            raw = md[0][1].decode(errors="replace") if md and md[0] and md[0][1] else ""
            lines = [l.strip() for l in raw.splitlines() if l.strip()]
            to = next((l for l in lines if l.lower().startswith("to:")), "")[3:].strip()
            sub = next((l for l in lines if l.lower().startswith("subject:")), "")[8:].strip()
            dt = next((l for l in lines if l.lower().startswith("date:")), "")[5:].strip()[:25]
            frm = next((l for l in lines if l.lower().startswith("from:")), "")[5:].strip()
            print(f"  - {dt} | from {frm[:34]:34} | to {to[:44]:44} | {sub[:40]}")
        break
    except Exception as e:
        print(f"[{box}] not selectable: {type(e).__name__}")
M.logout()
