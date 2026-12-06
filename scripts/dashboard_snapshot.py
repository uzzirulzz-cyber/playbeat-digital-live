#!/usr/bin/env python3
"""Generate PlayBeat admin-dashboard data snapshots from the real sales files.
Outputs (bundled into the Next app at build time, self-contained for deployment):
  src/data/crm.json      — 71 CRM leads (status/score/follow-up/deal facts, notes tail)
  src/data/ledger.json   — USDT invoice ledger (2 offered invoices) + rail constants
  src/data/outreach.json — parsed sent-log sections (dispatches, quotation, follow-up)
Truth rules mirrored: revenue $0.00 unless on-chain verified; snapshots carry no invented data."""
import csv
import json
import re
from datetime import datetime, timezone
from pathlib import Path

BASE = Path("/home/z/my-project")
OUT = BASE / "src" / "data"
OUT.mkdir(exist_ok=True)
NOW = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

# ---------------- CRM ----------------
with open(BASE / "download" / "playbeat-sales-crm.csv", newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

leads = []
for r in rows:
    notes = (r.get("notes") or "").strip()
    if len(notes) > 900:
        notes = "…" + notes[-900:]
    leads.append({
        "leadId": r["leadId"],
        "businessName": r["businessName"],
        "industry": r.get("industry", ""),
        "country": r.get("country", ""),
        "website": r.get("website", ""),
        "contactChannel": r.get("contactChannel", "")[:180],
        "productOfInterest": r.get("productOfInterest", ""),
        "score": int(r["score"] or 0),
        "status": r["status"],
        "lastContacted": r.get("lastContacted", ""),
        "nextFollowUp": r.get("nextFollowUp", ""),
        "expectedValueUsd": float(r["expectedValueUsd"] or 0),
        "notes": notes,
    })
by_status = {}
for l in leads:
    by_status[l["status"]] = by_status.get(l["status"], 0) + 1
ev_by_status = {}
for l in leads:
    ev_by_status[l["status"]] = round(ev_by_status.get(l["status"], 0) + l["expectedValueUsd"], 2)

crm = {
    "generatedAt": NOW,
    "source": "download/playbeat-sales-crm.csv",
    "total": len(leads),
    "byStatus": by_status,
    "expectedValueUsdByStatus": ev_by_status,
    "pipelineEvUsd": round(sum(l["expectedValueUsd"] for l in leads), 2),
    "leads": sorted(leads, key=lambda x: (-x["score"], x["leadId"])),
}
json.dump(crm, open(OUT / "crm.json", "w"), indent=1)
print(f"crm.json: {len(leads)} leads, statuses={by_status}, EV=${crm['pipelineEvUsd']}")

# ---------------- Ledger ----------------
led = json.load(open(BASE / "download" / "usdt-invoice-ledger.json", encoding="utf-8"))
ledger = {
    "generatedAt": NOW,
    "source": "download/usdt-invoice-ledger.json",
    "wallet": "TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59",
    "contract": "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t",
    "network": "TRON / TRC-20",
    "minConfirmations": 15,
    "explorer": "https://tronscan.org/#/address/TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59",
    "invoices": led.get("invoices", []),
}
json.dump(ledger, open(OUT / "ledger.json", "w"), indent=1)
offered = [i for i in ledger["invoices"] if i.get("status") == "offered"]
print(f"ledger.json: {len(ledger['invoices'])} invoices ({len(offered)} offered, "
      f"${sum(i['amountUsd'] for i in offered):,.2f})")

# ---------------- Outreach (parse sent-log markdown) ----------------
def parse_log(path: Path):
    sections = []
    cur = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        if line.startswith("## "):
            cur = {"title": line[3:].strip(), "rows": [], "paragraphs": []}
            sections.append(cur)
            continue
        if cur is None:
            continue
        if line.startswith("|") and line.count("|") >= 3:
            cells = [c.strip() for c in line.strip("|").split("|")]
            if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                continue  # separator row
            cur["rows"].append(cells)
        elif line.startswith("#"):
            continue
        elif line.strip():
            cur["paragraphs"].append(line.strip())
    return {"file": path.name, "sections": sections}

sections = [parse_log(BASE / "download" / "outreach-drafts" / "sent-log-2026-11-29.md"),
            parse_log(BASE / "download" / "outreach-drafts" / "sent-log-2026-11-30.md")]

outreach = {
    "generatedAt": NOW,
    "dailyCap": "40-60",
    "outboundToday": {"date": "2026-11-30", "count": 1,
                      "items": ["FOLLOW-UP 1 — PB-L-0051 MFD Services (Ehsan) quotation nudge, owner go"]},
    "logs": sections,
}
json.dump(outreach, open(OUT / "outreach.json", "w"), indent=1)
n_sec = sum(len(l["sections"]) for l in sections)
print(f"outreach.json: {n_sec} sections parsed from 2 sent-log files")
