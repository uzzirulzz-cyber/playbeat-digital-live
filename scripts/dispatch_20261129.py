#!/usr/bin/env python3
"""2026-11-29 dispatch: send the 7 email-reachable first-touch drafts via SpaceMail SMTP
(sales@playbeat.digital), in contact order, then update CRM for actually-sent leads only.

Truth rules: a lead is marked Contacted ONLY if SMTP accepted the message.
Credentials come from scripts/spacemail_smtp_sales.txt and are never printed."""
import csv, json, re, socket, ssl, sys, time
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
import smtplib

BASE = "/home/z/my-project"
DRAFTS = f"{BASE}/download/outreach-drafts"
CRM = f"{BASE}/download/playbeat-sales-crm.csv"
CREDS = f"{BASE}/scripts/spacemail_smtp_sales.txt"
SENTLOG_JSON = f"{BASE}/scripts/sent_log_20261129.json"
SENTLOG_MD = f"{DRAFTS}/sent-log-2026-11-29.md"
TODAY = "2026-11-29"
FOLLOWUP = "2026-12-03"  # +4 days, per Outreach Playbook 'Follow-up 1 (day 4)'

# --- creds ---
creds = {}
for line in open(CREDS, encoding="utf-8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        creds[k] = v
USER, PASS = creds["SMTP_USER"], creds["SMTP_PASS"]
FROM = f"{creds['FROM_NAME']} <{creds['FROM_ADDR']}>"

# --- queue: contact order (score desc), 7 email-reachable drafts ---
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

# --- parse drafts ---
messages = []
for lead_id, fname in QUEUE:
    text = open(f"{DRAFTS}/{fname}", encoding="utf-8").read()
    parts = text.split("\n---\n")
    assert len(parts) >= 2, f"{fname}: unexpected structure"
    header, email_part = parts[0], parts[1]
    tail = parts[2].strip() if len(parts) > 2 else ""
    # subject: two historical formats
    m = re.search(r"\*\*Subject: (.+?)\*\*", email_part)
    if m:
        subject = m.group(1).strip()
    else:
        m = re.search(r"\*\*Subject:\*\*\s*(.+)", email_part)
        assert m, f"{fname}: no subject"
        subject = m.group(1).strip()
    body = email_part[m.end():].strip()
    # strip embedded owner instructions (never send meta-notes)
    body = re.sub(r"\s*\*\(owner[^)]*\)\*", "", body)
    body = re.sub(r"\s*\(owner:[^)]*\)", "", body)
    # recipient: 'Channel when approved' line first, else first non-PlayBeat email in header
    ch = re.search(r"Channel when approved: (.+)", text)
    addr_m = EMAIL_RE.search(ch.group(1)) if ch else None
    if addr_m is None:
        for cand in EMAIL_RE.finditer(header):
            if "playbeat.digital" not in cand.group(0):
                addr_m = cand
                break
    assert addr_m, f"{fname}: no recipient email found"
    to_addr = addr_m.group(0)
    # signature: owner supplied no personal name -> sign as company (no invented person)
    body = body.replace(
        "[Owner name], PlayBeat Digital \u00b7 sales@playbeat.digital \u00b7 playbeat.digital",
        "PlayBeat Digital \u00b7 sales@playbeat.digital \u00b7 playbeat.digital")
    assert "[Owner name]" not in body, f"{fname}: placeholder left in body"
    # opt-out footer: append only when the tail section IS the compliance footer;
    # otherwise the body must already carry its own opt-out (e.g. BARNES P.S.)
    if "unsubscribe" in tail or "rather not hear" in tail:
        body = body + "\n\n" + tail
    assert ("unsubscribe" in body) or ("rather not hear" in body), f"{fname}: no opt-out in email"
    messages.append({"leadId": lead_id, "file": fname, "to": to_addr,
                     "subject": subject, "body": body})

print(f"Parsed {len(messages)} drafts. Recipients:")
for m_ in messages:
    print(f"  {m_['leadId']}  ->  {m_['to']}  ({m_['subject'][:60]}...)")

# --- connect + authenticate (verify BEFORE any send) ---
def connect_ssl_465():
    s = smtplib.SMTP_SSL(creds["SMTP_HOST"], int(creds["SMTP_PORT_SSL"]), timeout=25,
                         context=ssl.create_default_context())
    return s

def connect_starttls_587():
    s = smtplib.SMTP(creds["SMTP_HOST"], int(creds["SMTP_PORT_STARTTLS"]), timeout=25)
    s.ehlo(); s.starttls(context=ssl.create_default_context()); s.ehlo()
    return s

smtp = None
errs = []
for factory, label in [(connect_ssl_465, "465 SMTPS"), (connect_starttls_587, "587 STARTTLS")]:
    try:
        smtp = factory()
        code, resp = smtp.login(USER, PASS)
        assert 200 <= code <= 399, f"login refused: {code}"
        print(f"AUTH OK via {label} for {USER} (code {code})")
        break
    except Exception as e:
        errs.append(f"{label}: {type(e).__name__}")
        smtp = None
if smtp is None:
    print("AUTH FAILED on both ports:", "; ".join(errs))
    sys.exit(2)  # no send, no CRM change

# --- send in order ---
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
        print(f"FAILED {m_['leadId']} -> {m_['to']}  ({type(e).__name__})")
    time.sleep(2)  # gentle pacing between sends
try:
    smtp.quit()
except Exception:
    pass

sent = [r for r in results if r["status"] == "SENT"]
failed = [r for r in results if r["status"] == "FAILED"]
json.dump({"date": TODAY, "sender": creds["FROM_ADDR"], "results": results},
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
                            f" | SENT {TODAY} via {creds['FROM_ADDR']} (SpaceMail SMTP, host {creds['SMTP_HOST']}:{creds['SMTP_PORT_SSL']}) "
                            f"to {recipient} — draft {draft_file} — signed 'PlayBeat Digital' (owner supplied no personal name) "
                            f"— follow-up 1 due {FOLLOWUP} per playbook.")
    with open(CRM, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(rows)
    print(f"CRM updated: {len(sent)} leads -> Contacted, lastContacted={TODAY}, nextFollowUp={FOLLOWUP}")

# --- sent log markdown ---
with open(SENTLOG_MD, "w") as f:
    f.write(f"# Sent log — {TODAY} (first dispatch)\n\n")
    f.write("Transport: SpaceMail SMTP, host ")
    f.write(f"{creds['SMTP_HOST']}:{creds['SMTP_PORT_SSL']} (implicit TLS) — sender {creds['FROM_ADDR']}.\n")
    f.write("Signature: 'PlayBeat Digital · sales@playbeat.digital · playbeat.digital' — the owner supplied no personal sender name, so no person is named (draft files keep the `[Owner name]` placeholder for future sends).\n")
    f.write("Compliance: every message used the playbook subject style (truthful, no misleading claims), carried the sender identity, the published business site and the standard opt-out footer. NOTE for the owner: no physical postal address is published on playbeat.digital yet — CAN-SPAM requires one for commercial email; add it to the site footer before the next dispatch.\n\n")
    f.write("| # | Lead | Score | Recipient | Result | Message-ID |\n| --- | --- | --- | --- | --- | --- |\n")
    order = {"BARNES": 72, "Funded": 70, "Provident": 70, "Digital": 66, "Discovery": 65, "Leads": 63, "IBT": 63}
    for i, r in enumerate(results, 1):
        mid = r.get("messageId", "—")
        f.write(f"| {i} | {r['leadId']} | {order.get([k for k in order if k in r['file']][0] if any(k in r['file'] for k in order) else '', '')} | {r['to']} | {r['status']} | {mid} |\n")
    if failed:
        f.write("\nFailures (NOT logged as Contacted — CRM unchanged for these):\n")
        for r in failed:
            f.write(f"- {r['leadId']} -> {r['to']}: {r.get('error','?')}\n")

print(f"\nSUMMARY: {len(sent)} sent, {len(failed)} failed of {len(results)} queued.")
if failed:
    print("Failed leads (left 'Researched'):", ", ".join(r["leadId"] for r in failed))
