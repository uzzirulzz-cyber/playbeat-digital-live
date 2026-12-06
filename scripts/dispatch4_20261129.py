#!/usr/bin/env python3
"""Dispatch 4 (2026-11-29): send 5 first-touch drafts with VERIFIED published emails
(PB-L-0018 London Doctors Clinic 63, PB-L-0010 SKOLA 62, PB-L-0051 MFD Services 60,
PB-L-0034 DJ Jones Real Estate 59, PB-L-0017 AMA Global Auditing 58).
Truth rules: Contacted only if SMTP accepted. DNS pre-flight via dnspython against
authoritative Cloudflare NS (no subprocess). CRM channel corrections recorded with
provenance. Writes sent_log JSON d4 + sent-log MD section + draft banners."""
import csv
import json
import re
import ssl
import sys
import time
from datetime import datetime, timezone
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
import smtplib

import dns.resolver

BASE = "/home/z/my-project"
DRAFTS = f"{BASE}/download/outreach-drafts"
CRM = f"{BASE}/download/playbeat-sales-crm.csv"
CREDS = f"{BASE}/scripts/spacemail_smtp_sales.txt"
SENTLOG_JSON = f"{BASE}/scripts/sent_log_20261129_d4.json"
SENTLOG_MD = f"{DRAFTS}/sent-log-2026-11-29.md"
TODAY = "2026-11-29"
FOLLOWUP = "2026-12-03"

creds = {}
for line in open(CREDS, encoding="utf-8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        creds[k.strip()] = v.strip()
USER, PASS = creds["SMTP_USER"], creds["SMTP_PASS"]
FROM = f"{creds['FROM_NAME']} <{creds['FROM_ADDR']}>"

QUEUE = [
    ("PB-L-0018", "2026-11-29_PB-L-0018_London-Doctors-Clinic_first-touch.md"),
    ("PB-L-0010", "2026-11-29_PB-L-0010_SKOLA_first-touch.md"),
    ("PB-L-0051", "2026-11-29_PB-L-0051_MFD-Services_first-touch.md"),
    ("PB-L-0034", "2026-11-29_PB-L-0034_DJ-Jones-Real-Estate_first-touch.md"),
    ("PB-L-0017", "2026-11-29_PB-L-0017_AMA-Global-Auditing_first-touch.md"),
]
SCORE = {"PB-L-0018": 63, "PB-L-0010": 62, "PB-L-0051": 60,
         "PB-L-0034": 59, "PB-L-0017": 58}
EMAIL_RE = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9.-]{2,}")

# --- pre-flight: DNS via dnspython, both authoritative NS (IPs bootstrapped) ---
boot = dns.resolver.Resolver()
boot.lifetime = 10
ns_ips = []
for ns_name in ("ned.ns.cloudflare.com", "elma.ns.cloudflare.com"):
    ns_ips.extend(str(rr) for rr in boot.resolve(ns_name, "A"))
resolver = dns.resolver.Resolver(configure=False)
resolver.nameservers = ns_ips
resolver.lifetime = 15

def txt_records(name):
    ans = resolver.resolve(name, "TXT")
    return ["".join(s.decode() for s in rr.strings) for rr in ans]

spf, dmarc = [], []
for attempt in range(4):
    try:
        spf = [t for t in txt_records("playbeat.digital") if t.startswith("v=spf1")]
        dmarc = txt_records("_dmarc.playbeat.digital")
        if spf and "include:spf.spacemail.com" in spf[0] and dmarc:
            break
    except Exception as e:
        print(f"pre-flight attempt {attempt + 1} error: {type(e).__name__}: {e}")
    time.sleep(4)
assert spf and "include:spf.spacemail.com" in spf[0], f"SPF regressed: {spf}"
assert dmarc and "p=none" in dmarc[0], f"DMARC regressed: {dmarc}"
print(f"pre-flight SPF OK: {spf[0]}")
print(f"pre-flight DMARC OK: {dmarc[0]}")

# --- parse drafts (dispatch-3 logic) ---
messages = []
for lead_id, fname in QUEUE:
    text = open(f"{DRAFTS}/{fname}", encoding="utf-8").read()
    parts = text.split("\n---\n")
    assert len(parts) >= 2, f"{fname}: unexpected structure"
    header, email_part = parts[0], parts[1]
    tail = parts[2].strip() if len(parts) > 2 else ""
    assert "READY TO SEND" in header and "NOT SENT" in header, f"{fname}: already sent?"
    m = re.search(r"\*\*Subject: (.+?)\*\*", email_part) or \
        re.search(r"\*\*Subject:\*\*\s*(.+)", email_part)
    assert m, f"{fname}: no subject"
    subject = m.group(1).strip()
    body = email_part[m.end():].strip()
    body = re.sub(r"\s*\*\(owner[^)]*\)*", "", body)
    body = re.sub(r"\s*\(owner:[^)]*\)", "", body)
    ch = re.search(r"Channel when approved: (.+)", text)
    addr_m = EMAIL_RE.search(ch.group(1)) if ch else None
    if addr_m is None:
        for cand in EMAIL_RE.finditer(header):
            if "playbeat.digital" not in cand.group(0):
                addr_m = cand
                break
    assert addr_m, f"{fname}: no recipient email found"
    to_addr = addr_m.group(0)
    body = body.replace(
        "[Owner name], PlayBeat Digital \u00b7 sales@playbeat.digital \u00b7 playbeat.digital",
        "PlayBeat Digital \u00b7 sales@playbeat.digital \u00b7 playbeat.digital")
    assert "[Owner name]" not in body, f"{fname}: placeholder left in body"
    if "unsubscribe" in tail or "rather not hear" in tail:
        body = body + "\n\n" + tail
    assert ("unsubscribe" in body) or ("rather not hear" in body), f"{fname}: no opt-out"
    messages.append({"leadId": lead_id, "file": fname, "to": to_addr,
                     "subject": subject, "body": body})

print(f"Parsed {len(messages)} drafts. Recipients:")
for m_ in messages:
    print(f"  {m_['leadId']} ({SCORE[m_['leadId']]})  ->  {m_['to']}  ({m_['subject'][:52]}...)")

# --- connect + authenticate ---
def connect_ssl_465():
    return smtplib.SMTP_SSL(creds["SMTP_HOST"], int(creds["SMTP_PORT_SSL"]), timeout=25,
                            context=ssl.create_default_context())

def connect_starttls_587():
    s = smtplib.SMTP(creds["SMTP_HOST"], int(creds["SMTP_PORT_STARTTLS"]), timeout=25)
    s.ehlo(); s.starttls(context=ssl.create_default_context()); s.ehlo()
    return s

smtp = None
for factory, label in [(connect_ssl_465, "465 SMTPS"), (connect_starttls_587, "587 STARTTLS")]:
    try:
        smtp = factory()
        code, resp = smtp.login(USER, PASS)
        assert 200 <= code <= 399, f"login refused: {code}"
        print(f"AUTH OK via {label} (code {code})")
        break
    except Exception as e:
        print(f"{label}: {type(e).__name__}")
        smtp = None
if smtp is None:
    print("AUTH FAILED on both ports — no send, no CRM change")
    sys.exit(2)

# --- send ---
results = []
for m_ in messages:
    msg = EmailMessage()
    msg["From"] = FROM
    msg["To"] = m_["to"]
    msg["Subject"] = m_["subject"]
    msg["Reply-To"] = creds["FROM_ADDR"]
    msg["Date"] = formatdate(localtime=False)
    msg["Message-ID"] = make_msgid(domain="playbeat.digital")
    msg.set_content(m_["body"])
    try:
        smtp.send_message(msg)
        results.append({**{k: m_[k] for k in ("leadId", "to", "subject", "file")},
                        "status": "SENT", "messageId": msg["Message-ID"]})
        print(f"SENT {m_['leadId']} -> {m_['to']}  [{msg['Message-ID']}]")
    except Exception as e:
        results.append({**{k: m_[k] for k in ("leadId", "to", "subject", "file")},
                        "status": "FAILED", "error": f"{type(e).__name__}: {e}"})
        print(f"FAILED {m_['leadId']} -> {m_['to']}  ({type(e).__name__}: {e})")
    time.sleep(2)
try:
    smtp.quit()
except Exception:
    pass

sent = [r for r in results if r["status"] == "SENT"]
failed = [r for r in results if r["status"] == "FAILED"]
now_utc = datetime.now(timezone.utc).strftime("%H:%M")
json.dump({"date": TODAY, "dispatch": 4, "sender": creds["FROM_ADDR"],
           "sentAtUtc": now_utc, "results": results}, open(SENTLOG_JSON, "w"), indent=1)

# --- CRM update for SENT leads only + channel corrections (provenance kept) ---
CHANNEL_FIX = {
    "PB-L-0018": "enquiries@londondoctorsclinic.co.uk (published on site contact page, "
                 "fetched 2026-11-29; info@ also published) + website contact form",
    "PB-L-0010": "info@skola.co.uk (published on site homepage, fetched 2026-11-29) + "
                 "website contact form",
    "PB-L-0051": "info@mfd-services.com (published on site contact page, fetched "
                 "2026-11-29; earlier record truncated) + phone +966 54 865 6146",
    "PB-L-0017": "enquiry@amaaudit.com (published on amaaudit.com, fetched 2026-11-29; "
                 "earlier 'Info@amaudit.com' corrected as recording typo) + phone "
                 "+971 58 5810224",
    "PB-L-0034": "home@dijones.com.au (published on site; verified in CRM research "
                 "2026-11-25) + phone",
}
with open(CRM, newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    fields = reader.fieldnames
    rows = list(reader)
sent_ids = {r["leadId"] for r in sent}
for row in rows:
    lid = row["leadId"]
    if lid in sent_ids:
        row["status"] = "Contacted"
        row["lastContacted"] = TODAY
        row["nextFollowUp"] = FOLLOWUP
        recipient = next(r["to"] for r in sent if r["leadId"] == lid)
        draft_file = next(r["file"] for r in sent if r["leadId"] == lid)
        row["notes"] = (row["notes"] +
                        f" | SENT (dispatch 4) {TODAY} via {creds['FROM_ADDR']} "
                        f"(SpaceMail SMTP, host {creds['SMTP_HOST']}:{creds['SMTP_PORT_SSL']}) to {recipient} "
                        f"— draft {draft_file} — first touch. Signed 'PlayBeat Digital' "
                        f"(owner supplied no personal name). Follow-up 1 due {FOLLOWUP}.")
    if lid in CHANNEL_FIX and not row["contactChannel"].startswith(CHANNEL_FIX[lid][:20]):
        row["contactChannel"] = CHANNEL_FIX[lid]
if rows:
    with open(CRM, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(rows)
    print(f"CRM updated: {len(sent)} leads -> Contacted, follow-up {FOLLOWUP}; "
          f"channel records corrected for 5 leads")

# --- draft banners for SENT leads only ---
OLD = ("**Status: READY TO SEND — still NOT SENT.** Channel APPROVED by the owner 2026-11-28: "
       "email domain, sender `sales@playbeat.digital` (applied to the storefront footer + "
       "privacy contact). Dispatch transport live (SpaceMail SMTP, verified 2026-11-29): agent send.")
for r in sent:
    p = f"{DRAFTS}/{r['file']}"
    t = open(p, encoding="utf-8").read()
    NEW = (f"**Status: SENT (DISPATCH 4) {TODAY} ~{now_utc} UTC via sales@playbeat.digital "
           f"(SpaceMail SMTP, mail.spacemail.com:465 TLS) — accepted by SpaceMail; bounce watch "
           f"follows; first touch; message-ID in sent-log 'DISPATCH 4' table. Lead marked "
           f"Contacted; follow-up 1 due {FOLLOWUP}. Signed 'PlayBeat Digital' (owner supplied no "
           f"personal sender name). Prior status: READY TO SEND (channel approved 2026-11-28).**")
    assert OLD in t, f"banner not found in {r['file']}"
    t2 = t.replace(OLD, NEW, 1)
    assert "SENT (DISPATCH 4)" in t2
    open(p, "w", encoding="utf-8").write(t2)
    print(f"banner updated: {r['file']}")

# --- append DISPATCH 4 section to sent-log MD ---
with open(SENTLOG_MD, "a") as f:
    f.write("\n---\n\n")
    f.write(f"## DISPATCH 4 — 2026-11-29 ~{now_utc} UTC: 5 first-touch drafts, all recipients "
            f"verified-published emails\n\n")
    f.write("Same transport as dispatch 2/3 (SpaceMail SMTP 465 TLS). Pre-flight via dnspython "
            "against authoritative NS: SPF v=spf1 include:spf.spacemail.com ~all + DMARC p=none.\n")
    f.write("Recipient verification (all fetched live 2026-11-29): enquiries@londondoctorsclinic.co.uk "
            "and info@ on site contact page · info@skola.co.uk on homepage · info@mfd-services.com on "
            "contact page · home@dijones.com.au published on site (CRM 2026-11-25) · "
            "enquiry@amaaudit.com on amaaudit.com (CRM 'Info@amaudit.com' corrected as typo).\n")
    f.write("Daily volume now 16 outreach emails (cap 40–60).\n\n")
    f.write("| # | Lead | Score | Recipient | Result | Message-ID |\n| --- | --- | --- | --- | --- | --- |\n")
    for i, r in enumerate(results, 1):
        mid = r.get("messageId", "—")
        f.write(f"| {i} | {r['leadId']} | {SCORE.get(r['leadId'], '')} | {r['to']} | {r['status']} | {mid} |\n")
    if failed:
        f.write("\nFailures (NOT logged as Contacted — CRM unchanged for these):\n")
        for r in failed:
            f.write(f"- {r['leadId']} -> {r['to']}: {r.get('error','?')}\n")

print(f"\nSUMMARY: {len(sent)} accepted, {len(failed)} failed of {len(results)} queued.")
if failed:
    print("Failed leads (left 'Researched'):", ", ".join(r["leadId"] for r in failed))
