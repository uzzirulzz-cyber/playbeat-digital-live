#!/usr/bin/env python3
"""DISPATCH 5 — first-touch sends 2026-12-01 (owner-approved).

Owner message in IM session 2026-12-01: "pprove get sales which means money"
— explicit approval of the 4 READY first-touch drafts awaiting a send slot:
  PB-L-0059 Summer Boarding Courses  (72) info@summerboardingcourses.co.uk (verified on-site 2026-11-29)
  PB-L-0072 Matrix Education         (71) info@matrix.edu.au (verified on-site 2026-12-01)
  PB-L-0073 PROTRAINING              (69) marketing@protraining.net (verified on-site 2026-12-01)
  PB-L-0074 FIRE Saudi               (68) info@fire-saudi.com (verified on-site 2026-12-01)
Transport: SpaceMail SMTP mail.spacemail.com:465 (SPF pass, DMARC p=none — same
transport as dispatches 2-4, all delivered). Bodies verbatim from the approved
drafts; signature per house convention ('PlayBeat Digital' — owner supplies no
personal name). Daily cap 40-60: this cycle = 4. Credentials never printed.
Revenue stays $0.00 until a ledger-matched USDT payment verifies on-chain.
"""
import csv
import json
import re
import sqlite3
import ssl
import time
from datetime import datetime, timezone
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
import smtplib

BASE = "/home/z/my-project"
CRM = f"{BASE}/download/playbeat-sales-crm.csv"
CREDS = f"{BASE}/scripts/spacemail_smtp_sales.txt"
DR = f"{BASE}/download/outreach-drafts"
PANEL_DB = f"{BASE}/moonshine-admin/database/database.sqlite"

creds = {}
for line in open(CREDS, encoding="utf-8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        creds[k.strip()] = v.strip()
FROM = f"{creds['FROM_NAME']} <{creds['FROM_ADDR']}>"

SIG = "PlayBeat Digital · sales@playbeat.digital · playbeat.digital"
OPTOUT = 'You\'re receiving this because we believe it\'s relevant to your business. If you\'d rather not hear from us again, reply "unsubscribe" and we\'ll remove you immediately.'

SEND = [
    {
        "lead": "PB-L-0059", "to": "info@summerboardingcourses.co.uk",
        "subject": "One enquiry-and-enrolment system across your nine summer campuses",
        "intro": "I came across SBC — running nine summer campuses this year including Eton College, Dulwich College London, Earlscliffe, Dukes Cambridge and Oxford College, with the 2027 season already open for booking.",
        "pitch": "We build ready-to-deploy education systems — e.g. an Online Course Website: a course catalogue with syllabus previews and enrolment checkout so parents book the right programme at the right campus in one flow, instead of enquiries arriving by email across nine campuses and being handled manually.",
        "greet": "Hello Summer Boarding Courses team,",
        "draft": "2026-11-29_PB-L-0059_Summer-Boarding-Courses_first-touch.md",
        "sku": "PB-SVC-EDU-WEB",
    },
    {
        "lead": "PB-L-0072", "to": "info@matrix.edu.au",
        "subject": "One enrolment pipeline across Matrix's eight campuses",
        "greet": "Hello Matrix Education team,",
        "intro": "I came across Matrix Education — structured Year 3–12 tutoring across eight campuses including Chatswood, Parramatta, Strathfield and Sydney City, with enrolments arriving through a web form and a \u201cwe'll contact you within 24 hours\u201d promise.",
        "pitch": "We build ready-to-deploy CRM systems — e.g. a Sales + Leads CRM: every enrolment enquiry captured in one pipeline, routed to the right campus and answered inside an SLA, so parents get a same-day answer instead of waiting up to 24 hours.",
        "draft": "2026-11-30_PB-L-0072_Matrix-Education_first-touch.md",
        "sku": "PB-SVC-CRM-SALES",
    },
    {
        "lead": "PB-L-0073", "to": "marketing@protraining.net",
        "subject": "A bilingual LMS behind PROTRAINING's corporate programmes",
        "greet": "Hello PROTRAINING team,",
        "intro": "I came across PROTRAINING — a KHDA-licensed corporate training provider in Dubai since 2003, delivering leadership, sales, AI and simulation programmes in English, Arabic and bilingual formats from Dubai Silicon Oasis.",
        "pitch": "We build ready-to-deploy education systems — e.g. a Learning Management System: a course catalogue with corporate cohort management, progress tracking and verifiable certificates, so programme delivery and client reporting live in one platform instead of slide folders and spreadsheets.",
        "draft": "2026-11-30_PB-L-0073_PROTRAINING_first-touch.md",
        "sku": "PB-SVC-EDU-LMS",
    },
    {
        "lead": "PB-L-0074", "to": "info@fire-saudi.com",
        "subject": "An investor-facing listing portal for FIRE Saudi's Riyadh pipeline",
        "greet": "Hello FIRE Saudi team,",
        "intro": "I came across FIRE Saudi — a Riyadh agency with its head office in KAFD, serving expats, foreign investors and companies with rent, buy, office and investment services under a European-standards positioning.",
        "pitch": "We build ready-to-deploy real estate systems — e.g. a Property Listing Portal: multilingual listing search with saved enquiries routed per agent, so growing investor enquiries are tracked and answered fast instead of landing in a shared inbox.",
        "draft": "2026-11-30_PB-L-0074_FIRE-Saudi_first-touch.md",
        "sku": "PB-SVC-RE-PORTAL",
    },
]

now_utc = datetime.now(timezone.utc)
stamp = now_utc.strftime("%Y-%m-%d %H:%M")

results = []
smtp = smtplib.SMTP_SSL(creds["SMTP_HOST"], int(creds["SMTP_PORT_SSL"]), timeout=25,
                        context=ssl.create_default_context())
code, resp = smtp.login(creds["SMTP_USER"], creds["SMTP_PASS"])
assert 200 <= code <= 399, f"login refused: {code}"
print(f"AUTH OK (code {code})")

for i, m in enumerate(SEND, start=1):
    body = (
        f"{m['greet']}\n\n"
        f"{m['intro']}\n\n"
        f"{m['pitch']}\n\n"
        "Worth a 15-minute walkthrough? I can show the exact workflow on your use case.\n\n"
        f"{SIG}\n\n"
        f"---\n{OPTOUT}\n"
    )
    msg = EmailMessage()
    msg["From"] = FROM
    msg["To"] = m["to"]
    msg["Subject"] = m["subject"]
    msg["Reply-To"] = creds["FROM_ADDR"]
    msg["Date"] = formatdate(localtime=False)
    msg["Message-ID"] = make_msgid(domain="playbeat.digital")
    msg.set_content(body)
    smtp.send_message(msg)
    mid = msg["Message-ID"]
    m["msgid"] = mid
    m["body"] = body
    results.append(m)
    print(f"SENT {i}/4 {m['lead']} -> {m['to']}  [{mid}]")
    time.sleep(2)
smtp.quit()
print("SMTP session closed (4x 250 accepted at submission)")

# --- update draft files: status line -> SENT ---
for m in results:
    p = f"{DR}/{m['draft']}"
    txt = open(p, encoding="utf-8").read()
    txt = re.sub(
        r"\*\*Status: READY TO SEND[^*]+\*\*",
        f"**Status: SENT 2026-12-01 ~{stamp[11:16]} UTC to {m['to']} (owner-approved dispatch 5) "
        f"— Message-ID {m['msgid']}. Bounce-watch result recorded in sent-log-2026-12-01.md.**",
        txt, count=1)
    open(p, "w", encoding="utf-8").write(txt)
print("draft files marked SENT")

# --- bounce watch: read-only IMAP sweep 75s after last send ---
time.sleep(75)
import imaplib
import email as _email
from email.header import decode_header, make_header
M = imaplib.IMAP4_SSL(creds["SMTP_HOST"], 993, ssl_context=ssl.create_default_context())
M.login(creds["SMTP_USER"], creds["SMTP_PASS"])
M.select("INBOX", readonly=True)
typ, d = M.search(None, "ALL")
ids = d[0].split()
total = len(ids)
bounce = 0
recent_bad = []
for seq in ids[-8:]:
    typ, dd = M.fetch(seq, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])")
    raw = dd[0][1].decode("utf-8", "ignore")
    frm = str(make_header(decode_header(_email.message_from_string(raw).get("From", ""))))
    subj = str(make_header(decode_header(_email.message_from_string(raw).get("Subject", ""))))
    date = _email.message_from_string(raw).get("Date", "")
    if ("mailer-daemon" in frm.lower() or "postmaster@" in frm.lower()
            or "Undeliverable" in subj or "Delivery Status" in subj):
        bounce += 1
        recent_bad.append(f"{date} | {frm} | {subj[:70]}")
M.logout()
watch_verdict = "ZERO bounces — consistent with accepted delivery (same signature as dispatches 2-4)" \
    if bounce == 0 else f"{bounce} bounce notice(s) in the tail of the inbox"
print(f"BOUNCE WATCH (75s): inbox total {total} | {watch_verdict}")
for b in recent_bad:
    print("  NDR:", b)

# --- CRM: 4 leads -> Contacted, lastContacted 2026-12-01, nextFollowUp 2026-12-05 ---
with open(CRM, newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    fields = reader.fieldnames
    rows = list(reader)
for row in rows:
    for m in results:
        if row["leadId"] == m["lead"]:
            row["status"] = "Contacted"
            row["lastContacted"] = "2026-12-01"
            row["nextFollowUp"] = "2026-12-05"
            row["notes"] = (row["notes"] +
                f" | SENT (dispatch 5, first touch) 2026-12-01 ~{stamp[11:16]} UTC via "
                f"sales@playbeat.digital (SpaceMail SMTP) to {m['to']} — draft {m['draft']} "
                f"(verbatim, owner-approved 'pprove get sales' in IM 2026-12-01). Signature "
                f"'PlayBeat Digital' (owner supplied no personal name). Message-ID {m['msgid']}. "
                f"Follow-up 1 due 2026-12-05 per playbook day-4 rule. Bounce watch: {watch_verdict}.")
            break
with open(CRM, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader(); w.writerows(rows)
print("CRM: 4 leads -> Contacted, nextFollowUp -> 2026-12-05")

# --- sent log 2026-12-01 ---
with open(f"{DR}/sent-log-2026-12-01.md", "w", encoding="utf-8") as f:
    f.write("# Sent log — 2026-12-01\n\n")
    f.write("Transport: SpaceMail SMTP, host mail.spacemail.com:465 (implicit TLS) — sender ")
    f.write("sales@playbeat.digital. Daily outbound cap 40–60; counter below.\n\n")
    f.write("## DISPATCH 5 — owner-approved first-touch batch — ")
    f.write(f"2026-12-01 ~{stamp[11:16]} UTC\n\n")
    f.write("Owner go: explicit approval in IM session 2026-12-01 ('pprove get sales which means ")
    f.write("money') of the 4 READY drafts (verified inboxes on-site). Bodies verbatim from the ")
    f.write("approved drafts; signature 'PlayBeat Digital' (owner supplies no personal name); ")
    f.write("opt-out footer included; no client names, no fabricated claims — playbook compliant.\n\n")
    f.write("| # | Lead | Score | Recipient | Content | Result | Message-ID |\n")
    f.write("| --- | --- | --- | --- | --- | --- | --- |\n")
    for i, m in enumerate(results, start=1):
        f.write(f"| {i} | {m['lead']} | {72 if m['lead']=='PB-L-0059' else 71 if m['lead']=='PB-L-0072' else 69 if m['lead']=='PB-L-0073' else 68} "
                f"| {m['to']} | {m['sku']} first-touch | SENT (owner go) | {m['msgid']} |\n")
    f.write(f"\n**Bounce watch 75s after last send:** inbox total {total} — {watch_verdict}.\n\n")
    f.write("Outbound total 2026-12-01: 4 (cap 40–60). CRM: 4 leads -> Contacted, follow-up 1 ")
    f.write("due 2026-12-05. Ledger: 2 invoices stay 'offered' (MFD $9,500). Revenue: $0.00 ")
    f.write("verified until a ledger-matched USDT TRC-20 payment clears 15+ confirmations with ")
    f.write("explorer hash. Money paths live: (1) MFD $9,500 quotation reply (nudge out 11-30), ")
    f.write("(2) these 4 first-touches -> demo -> quotation.\n")
print("sent-log-2026-12-01.md created")

# --- README queue update ---
with open(f"{DR}/README.md", "a", encoding="utf-8") as f:
    f.write("\n---\n\n## 2026-12-01 DISPATCH 5 — owner-approved send of the 4 READY drafts\n\n")
    f.write("PB-L-0059 SBC (72) · PB-L-0072 Matrix Education (71) · PB-L-0073 PROTRAINING (69) · ")
    f.write("PB-L-0074 FIRE Saudi (68) — all inboxes verified on-site before send; Message-IDs and ")
    f.write("bounce watch in sent-log-2026-12-01.md. Next to draft (due 12-01, no drafts): ")
    f.write("PB-L-0061 AIM Auditing (66), PB-L-0062 Velocity MENA (65), PB-L-0063 St Giles (62), ")
    f.write("PB-L-0064 BSW (62) + overdue PB-L-0016/0008/0050 — inbox verification first.\n")
print("README updated")

# --- MoonShine panel DB sync (SQLite direct) ---
con = sqlite3.connect(PANEL_DB)
cur = con.cursor()
for m in results:
    cur.execute(
        "UPDATE leads SET status='Contacted', last_contacted='2026-12-01', "
        "next_follow_up='2026-12-05' WHERE lead_id=?", (m["lead"],))
    cur.execute(
        "INSERT INTO outreach_logs (sent_at, lead_id, recipient, kind, result, message_id, "
        "summary, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?)",
        ("2026-12-01", m["lead"], m["to"], "Dispatch 5 — first touch (owner-approved)",
         "SENT", m["msgid"], f"{m['sku']} first-touch; draft {m['draft']}",
         now_utc.strftime("%Y-%m-%d %H:%M:%S"), now_utc.strftime("%Y-%m-%d %H:%M:%S")))
con.commit()
q = cur.execute("SELECT status, COUNT(*) FROM leads GROUP BY status").fetchall()
o = cur.execute("SELECT COUNT(*) FROM outreach_logs").fetchone()[0]
con.close()
print(f"panel DB synced: leads {dict(q)}, outreach_logs {o}")
