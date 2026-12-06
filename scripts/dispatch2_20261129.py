#!/usr/bin/env python3
"""Dispatch 2 (2026-11-29, post-DNS-fix): re-send the same 7 first-touch drafts via
SpaceMail SMTP. First dispatch (01:14 UTC) was rejected on DMARC before delivery;
DNS now fixed (SPF pass, DMARC p=none, envelope-from aligned — proven by self-test).
Recipients never received attempt 1, so this is the first DELIVERED touch.

Truth rules: a lead is marked Contacted only if SMTP accepted the message.
Writes sent_log JSON to a NEW file and APPENDS a Dispatch-2 section to the sent-log MD.
Credentials never printed."""
import csv
import json
import re
import ssl
import sys
import time
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
import smtplib

BASE = "/home/z/my-project"
DRAFTS = f"{BASE}/download/outreach-drafts"
CRM = f"{BASE}/download/playbeat-sales-crm.csv"
CREDS = f"{BASE}/scripts/spacemail_smtp_sales.txt"
SENTLOG_JSON = f"{BASE}/scripts/sent_log_20261129_d2.json"
SENTLOG_MD = f"{DRAFTS}/sent-log-2026-11-29.md"
TODAY = "2026-11-29"
FOLLOWUP = "2026-12-03"

creds = {}
for line in open(CREDS, encoding="utf-8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        creds[k] = v
USER, PASS = creds["SMTP_USER"], creds["SMTP_PASS"]
FROM = f"{creds['FROM_NAME']} <{creds['FROM_ADDR']}>"

QUEUE = [
    ("PB-L-0001", "2026-11-25_PB-L-0001_BARNES-Dubai_first-touch.md"),
    ("PB-L-0032", "2026-11-29_PB-L-0032_Funded-Trading-Plus_first-touch.md"),
    ("PB-L-0005", "2026-11-27_PB-L-0005_Provident-Estate_first-touch.md"),
    ("PB-L-0012", "2026-11-27_PB-L-0012_Digital-Nexa_first-touch.md"),
    ("PB-L-0009", "2026-11-27_PB-L-0009_Discovery-Summer_first-touch.md"),
    ("PB-L-0023", "2026-11-28_PB-L-0023_Leads-Dubai_first-touch.md"),
    ("PB-L-0033", "2026-11-29_PB-L-0033_IBT_first-touch.md"),
]
EMAIL_RE = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9.-]{2,}")

# --- pre-flight: DNS still fixed? (robust: authoritative NS + system resolver fallback) ---
import subprocess
def txt_any(name):
    """Try authoritative NS servers, then the system resolver; return TXT records."""
    for args in (["nslookup", "-type=TXT", name, "ned.ns.cloudflare.com"],
                 ["nslookup", "-type=TXT", name, "elma.ns.cloudflare.com"],
                 ["nslookup", "-type=TXT", name]):
        try:
            r = subprocess.run(args, capture_output=True, text=True, timeout=20)
            lines = [l.split("text = ", 1)[1].strip().strip('"')
                     for l in r.stdout.splitlines() if "text =" in l]
            if lines:
                return lines
            print(f"  [preflight] empty read via {'@' + args[-1] if len(args) > 3 else 'resolver'}")
        except Exception as e:
            print(f"  [preflight] {type(e).__name__} via {args[-1]}")
    return []
spf = []
for attempt in range(4):
    spf = [t for t in txt_any("playbeat.digital") if t.startswith("v=spf1")]
    if spf and "include:spf.spacemail.com" in spf[0]:
        break
    print(f"pre-flight attempt {attempt + 1}: no SPF read — retrying")
    time.sleep(4)
assert spf and "include:spf.spacemail.com" in spf[0], f"SPF regressed: {spf}"
print(f"pre-flight SPF OK: {spf[0]}")

# --- parse drafts (same logic as dispatch 1) ---
messages = []
for lead_id, fname in QUEUE:
    text = open(f"{DRAFTS}/{fname}", encoding="utf-8").read()
    parts = text.split("\n---\n")
    assert len(parts) >= 2, f"{fname}: unexpected structure"
    header, email_part = parts[0], parts[1]
    tail = parts[2].strip() if len(parts) > 2 else ""
    m = re.search(r"\*\*Subject: (.+?)\*\*", email_part) or \
        re.search(r"\*\*Subject:\*\*\s*(.+)", email_part)
    assert m, f"{fname}: no subject"
    subject = m.group(1).strip()
    body = email_part[m.end():].strip()
    body = re.sub(r"\s*\*\(owner[^)]*\)\*", "", body)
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
    print(f"  {m_['leadId']}  ->  {m_['to']}  ({m_['subject'][:56]}...)")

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
json.dump({"date": TODAY, "dispatch": 2, "sender": creds["FROM_ADDR"], "results": results},
          open(SENTLOG_JSON, "w"), indent=1)

# --- CRM update for SENT leads only ---
if sent:
    with open(CRM, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        rows = list(reader)
    sent_ids = {r["leadId"] for r in sent}
    for row in rows:
        if row["leadId"] in sent_ids:
            row["status"] = "Contacted"
            row["lastContacted"] = TODAY
            row["nextFollowUp"] = FOLLOWUP
            recipient = next(r["to"] for r in sent if r["leadId"] == row["leadId"])
            draft_file = next(r["file"] for r in sent if r["leadId"] == row["leadId"])
            row["notes"] = (row["notes"] +
                            f" | SENT (dispatch 2, post-DNS-fix) {TODAY} via {creds['FROM_ADDR']} "
                            f"(SpaceMail SMTP, host {creds['SMTP_HOST']}:{creds['SMTP_PORT_SSL']}) to {recipient} "
                            f"— draft {draft_file} — first dispatch same day bounced pre-delivery on DMARC (pre-fix DNS); "
                            f"re-send after SPF fix + DMARC p=none, envelope-from aligned (self-test verified). "
                            f"Signed 'PlayBeat Digital' (owner supplied no personal name). Follow-up 1 due {FOLLOWUP}.")
    with open(CRM, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(rows)
    print(f"CRM updated: {len(sent)} leads -> Contacted, follow-up {FOLLOWUP}")

# --- append Dispatch-2 section to sent-log MD (keep history) ---
score = {"BARNES": 72, "Funded": 70, "Provident": 70, "Digital": 66,
         "Discovery": 65, "Leads": 63, "IBT": 63}
with open(SENTLOG_MD, "a") as f:
    f.write("\n---\n\n")
    f.write("## DISPATCH 2 — 2026-11-29, post-DNS-fix re-send of the same 7 drafts\n\n")
    f.write("Pre-flight proof (self-test sales@→sales@ via SpaceMail inbound auth engine): ")
    f.write("spf=pass (104.207.68.12 permitted), envelope Return-Path now sales@playbeat.digital ")
    f.write("(aligned), DMARC evaluation pass under published policy p=none. DKIM: SpaceMail signs ")
    f.write("d=playbeat.digital s=spacemail, but key not yet published (wildcard placeholder empty) — ")
    f.write("pending owner paste; not a delivery blocker under p=none.\n")
    f.write("Attempt 1 (01:14 UTC) was rejected by recipients before delivery; nobody received it, ")
    f.write("so this is the FIRST delivered touch to these addresses.\n\n")
    f.write("| # | Lead | Score | Recipient | Result | Message-ID |\n| --- | --- | --- | --- | --- | --- |\n")
    for i, r in enumerate(results, 1):
        mid = r.get("messageId", "—")
        key = next((k for k in score if k.lower() in r["file"].lower()), "")
        f.write(f"| {i} | {r['leadId']} | {score.get(key, '')} | {r['to']} | {r['status']} | {mid} |\n")
    if failed:
        f.write("\nFailures (NOT logged as Contacted — CRM unchanged for these):\n")
        for r in failed:
            f.write(f"- {r['leadId']} -> {r['to']}: {r.get('error','?')}\n")

print(f"\nSUMMARY: {len(sent)} accepted, {len(failed)} failed of {len(results)} queued.")
if failed:
    print("Failed leads (left 'Researched'):", ", ".join(r["leadId"] for r in failed))
