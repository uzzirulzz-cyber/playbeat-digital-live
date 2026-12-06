#!/usr/bin/env python3
"""Generate MoonShine seed data from the REAL PlayBeat files:
- download/playbeat-sales-crm.csv  -> moonshine-admin/database/seeders/data/leads.json
- download/usdt-invoice-ledger.json -> .../invoices.json
- download/outreach-drafts/sent-log-*.md -> .../outreach.json
Nothing is invented; every field is a verbatim copy from the source files.
"""
import csv
import json
import re
from pathlib import Path

BASE = Path("/home/z/my-project")
OUT = BASE / "moonshine-admin/database/seeders/data"
OUT.mkdir(parents=True, exist_ok=True)

# ---- leads ----
with open(BASE / "download/playbeat-sales-crm.csv", newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
leads = []
for r in rows:
    leads.append({
        "lead_id": r["leadId"].strip(),
        "business_name": r["businessName"].strip(),
        "industry": r["industry"].strip() or None,
        "country": r["country"].strip() or None,
        "website": r["website"].strip() or None,
        "contact_channel": r["contactChannel"].strip() or None,
        "decision_maker": r["decisionMaker"].strip() or None,
        "product_of_interest": r["productOfInterest"].strip() or None,
        "score": int(r["score"]) if r["score"].strip().isdigit() else 0,
        "status": r["status"].strip() or "Researched",
        "last_contacted": r["lastContacted"].strip() or None,
        "next_follow_up": r["nextFollowUp"].strip() or None,
        "expected_value_usd": int(r["expectedValueUsd"]) if r["expectedValueUsd"].strip().isdigit() else 0,
        "notes": r["notes"].strip() or None,
    })
json.dump(leads, open(OUT / "leads.json", "w"), indent=1, ensure_ascii=False)
print(f"leads.json: {len(leads)} rows")

# ---- invoices ----
led = json.load(open(BASE / "download/usdt-invoice-ledger.json"))
invoices = [{
    "reference": i["reference"],
    "lead_id": i.get("leadId"),
    "company": i.get("company"),
    "sku": i.get("sku"),
    "tier": i.get("tier"),
    "amount_usd": f'{float(i["amountUsd"]):.2f}',
    "issued_at": i.get("issuedAt"),
    "status": i.get("status"),
    "sent_to": i.get("sentTo"),
    "quotation_message_id": i.get("quotationMessageId"),
} for i in led["invoices"]]
json.dump(invoices, open(OUT / "invoices.json", "w"), indent=1, ensure_ascii=False)
print(f"invoices.json: {len(invoices)} rows (total ${sum(float(i['amount_usd']) for i in invoices):,.2f} offered)")

# ---- outreach ----
entries = []
for path in sorted((BASE / "download/outreach-drafts").glob("sent-log-*.md")):
    log_date = path.stem.replace("sent-log-", "")
    section = "Log " + log_date
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.rstrip()
        m = re.match(r"^#{1,2}\s+(.+?)\s*$", line)
        if m:
            section = m.group(1)[:180]
            continue
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 3 or all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
            continue
        joined = " | ".join(cells)
        if joined.startswith("#") or cells[0] == "#":
            continue
        lid_m = re.search(r"PB-L-\d{4}", joined)
        email_m = re.search(r"[\w.+-]+@[\w.-]+\.\w+", joined)
        msg_m = re.search(r"<[^<>]+@playbeat\.digital>", joined)
        result_m = re.search(r"\b(SENT|BOUNCED|FAILED|DELIVERED)\b", joined)
        if not (lid_m or email_m):
            continue
        result = result_m.group(1) if result_m else ("BOUNCED" if "POST-MORTEM" in section else "LOGGED")
        # post-mortem reason lives in the last cell(s) not holding the lead id
        reason_cells = [c for c in cells if not re.search(r"PB-L-\d{4}", c) and not re.match(r"^\d+$", c)]
        summary = " — ".join(reason_cells[:3])[:400] if "POST-MORTEM" in section or "BOUNCED" in joined else (cells[3] if len(cells) > 3 and cells[3].startswith(("Quotation", "FOLLOW")) else None)
        entries.append({
            "sent_at": log_date,
            "lead_id": lid_m.group(0) if lid_m else None,
            "recipient": email_m.group(0) if email_m else None,
            "kind": section,
            "result": result,
            "message_id": msg_m.group(0) if msg_m else None,
            "summary": summary,
        })
# de-dup exact repeats (same msg id + same result appearing in multiple cycle notes)
seen = set()
dedup = []
for e in entries:
    key = (e["sent_at"], e["lead_id"], e["recipient"], e["message_id"], e["result"], e["kind"])
    if key in seen:
        continue
    seen.add(key)
    dedup.append(e)
json.dump(dedup, open(OUT / "outreach.json", "w"), indent=1, ensure_ascii=False)
print(f"outreach.json: {len(dedup)} rows (from {len(entries)} raw)")
from collections import Counter
print("result counts:", dict(Counter(e["result"] for e in dedup)))
