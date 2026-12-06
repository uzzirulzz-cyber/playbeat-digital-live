#!/usr/bin/env python3
"""Day-end cycle 2026-11-29 (evening): update outreach README, sent-log, and the
daily report with the day-end operations section + tomorrow's priorities."""
import csv

BASE = "/home/z/my-project"
CRM = f"{BASE}/download/playbeat-sales-crm.csv"
README = f"{BASE}/download/outreach-drafts/README.md"
SENTLOG = f"{BASE}/download/outreach-drafts/sent-log-2026-11-29.md"
REPORT = f"{BASE}/download/sales-reports/report-2026-11-29.md"

with open(CRM, newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
from collections import Counter
st = Counter(r["status"] for r in rows)
ge60 = [r for r in rows if r["score"].isdigit() and int(r["score"]) >= 60]
ev_all = sum(int(r["expectedValueUsd"]) for r in rows if r["expectedValueUsd"].isdigit())
ev_new = sum(int(r["expectedValueUsd"]) for r in rows
             if r["leadId"] >= "PB-L-0058" and r["expectedValueUsd"].isdigit())
print(f"CRM {len(rows)} rows | {dict(st)} | score>=60: {len(ge60)} | EV all: {ev_all:,} | EV new-14: {ev_new:,}")

NEW_ROWS = [
    ("PB-L-0058", "Metropolitan Premium Properties", "72", "2026-11-30", "site contact form (email unverified)", "PB-SVC-RE-MAPS", "2026-11-29_PB-L-0058_Metropolitan-Premium-Properties_first-touch.md"),
    ("PB-L-0059", "Summer Boarding Courses (SBC)", "72", "2026-11-30", "info@summerboardingcourses.co.uk (verified on-site)", "PB-SVC-EDU-WEB", "2026-11-29_PB-L-0059_Summer-Boarding-Courses_first-touch.md"),
    ("PB-L-0060", "Keller Williams Saudi Arabia", "68", "2026-11-30", "site contact form (email unverified)", "PB-SVC-CRM-SALES", "2026-11-29_PB-L-0060_KW-Saudi-Arabia_first-touch.md"),
    ("PB-L-0061", "AIM Auditing", "66", "2026-12-01", "site contact form (email unverified)", "PB-SVC-BW-PORTAL", "—"),
    ("PB-L-0062", "Velocity MENA", "65", "2026-12-01", "site contact form (email unverified)", "PB-SVC-LEAD-AUTO", "—"),
    ("PB-L-0063", "St Giles International", "62", "2026-12-01", "site contact form (email unverified)", "PB-SVC-EDU-WEB", "—"),
    ("PB-L-0064", "Business Setup Worldwide Services (BSW)", "62", "2026-12-01", "site contact form (email unverified)", "PB-SVC-CRM-SALES", "—"),
    ("PB-L-0065", "samedaydoctor", "60", "2026-12-01", "site contact form (email unverified)", "PB-SVC-CRM-SALES", "—"),
    ("PB-L-0066", "The London General Practice", "60", "2026-12-02", "site contact form (email unverified)", "PB-SVC-CRM-SALES", "—"),
    ("PB-L-0067", "D&B Properties", "60", "2026-12-02", "site contact form (email unverified)", "PB-SVC-RE-PORTAL", "—"),
    ("PB-L-0068", "Sultan Middle East Real Estate", "58", "2026-12-02", "site contact form (email unverified)", "PB-SVC-RE-PORTAL", "—"),
    ("PB-L-0069", "ConnectLead", "58", "2026-12-02", "site contact form (email unverified)", "PB-SVC-LEAD-DASH", "—"),
    ("PB-L-0070", "Freightworks", "56", "2026-12-02", "phone published; email unverified", "PB-SVC-CRM-DASH", "—"),
    ("PB-L-0071", "Leadee", "54", "2026-12-02", "site contact form (email unverified)", "PB-SVC-LEAD-DASH", "—"),
]

with open(README, "a", encoding="utf-8") as f:
    f.write("\n---\n\n## 2026-11-29 EVENING CYCLE — 14 new leads researched (PB-L-0058 → PB-L-0071, EV $49,500 at list prices)\n\n")
    f.write("| # | Lead | Score | Contact due | Channel (verification state) | SKU | Draft |\n| --- | --- | --- | --- | --- | --- | --- |\n")
    for i, (lid, biz, score, due, chan, sku, draft) in enumerate(NEW_ROWS, start=22):
        f.write(f"| {i} | {lid} · {biz} | {score} | {due} | {chan} | {sku} | {draft} |\n")
    f.write("\nCycle rule applied: drafted the **3 highest-scored leads due for contact** after the append — "
            "PB-L-0058 (72), PB-L-0059 (72), PB-L-0060 (68). PB-L-0059's inbox is verified on-site; "
            "PB-L-0058 and PB-L-0060 are HOLD (no published email seen: Cloudflare-gated contact page / "
            "timeout — do NOT send until a published inbox is verified).\n\n")
    f.write("Next to draft (highest-scored due without drafts, carried from 2026-11-29 morning): "
            "PB-L-0016 Elevate Accounting & Auditing (63; site 403 to agent fetcher — email still unverified, "
            "retry with different method) · PB-L-0008 British Summer School (62) · PB-L-0004 Wimbledon School "
            "of English (61) · PB-L-0007 The London School of English (61) · PB-L-0021 Masterpiece Property (61) · "
            "PB-L-0050 Private GP Services (61, due 11-30). All need a published inbox verified on-site first.\n")
print("README updated")

with open(SENTLOG, "a", encoding="utf-8") as f:
    f.write("\n---\n\n## DAY-END CYCLE — 2026-11-30 00:00 +08 (2026-11-29 ~16:00 UTC)\n\n")
    f.write("14 new leads researched and appended (PB-L-0058 → PB-L-0071, scores 54–72, EV $49,500 at catalog "
            "list prices, sources in CRM notes). 3 first-touch drafts prepared per the cycle rule: PB-L-0058 "
            "Metropolitan (RE-MAPS $7,900), PB-L-0059 SBC (EDU-WEB $1,400; inbox verified on-site), PB-L-0060 KW "
            "Saudi Arabia (CRM-SALES $4,050). **Nothing was sent in this cycle** — PB-L-0059 sendable on owner "
            "approval; PB-L-0058/0060 HOLD pending email verification. Outbound total for 2026-11-29 stays "
            "16 (15 first-touch + 1 quotation reply, all owner-approved). CRM: 71 leads — 1 Qualified, 15 "
            "Contacted, 55 Researched. Revenue truth: $0.00 verified; $9,500 invoiced-unverified (2 offers to "
            "MFD). USDT watcher: 0 verified sales, 10 unmatched historical inflows never counted.\n")
print("sent-log updated")

REPORT_SEC = f"""

---

## DAY-END OPERATIONS CYCLE — 2026-11-30 00:00 +08 (2026-11-29 ~16:00 UTC)

**PLAYBEAT DIGITAL — DAILY SALES REPORT (day-end edition, 2026-11-29 operations day)**

1. **Repositories/assets audited:** catalog (10 sheets) re-read this cycle; CRM 71 rows integrity-checked; USDT
   ledger 2 invoices; worker live via playbeat.digital (admin session re-minted for the WhatsApp rail probe).
2. **Commercial products cataloged:** 33 SKUs (unchanged; prices re-verified for scoring — RE-MAPS $7,900,
   CRM-SALES $4,050, EDU-WEB $1,400, BW-PORTAL $6,400, LEAD-AUTO $3,900).
3. **New buyers identified:** **14** (PB-L-0058 → PB-L-0071) across ICP verticals — UAE real estate (Metropolitan
   72, D&B 60), UK education (SBC 72, St Giles 62), KSA real estate (KW Saudi 68, Sultan ME 58), UAE audit/company-
   formation (AIM 66, BSW 62), lead-gen (Velocity MENA 65, ConnectLead 58, Leadee 54), UK private GP (samedaydoctor
   60, London General Practice 60), logistics (Freightworks 56). Sources recorded per-lead in CRM notes.
4. **Qualified leads (score ≥60):** {len(ge60)} of {len(rows)} ({round(100*len(ge60)/len(rows))}%).
5. **Outreach messages sent:** **16 total on 2026-11-29** (15 first-touch across dispatches 2–4 + 1 quotation reply
   to MFD) — all owner-approved; this evening cycle sent **0** (drafts only, per cycle rule).
6. **Responses received:** 1 human reply (MFD CEO — Qualified) + 1 autoresponder (Discovery Summer, not counted).
7. **Demonstrations completed:** 0.
8. **Proposals submitted:** 1 formal quotation (2 SKUs, refs PB-20261129-001/002).
9. **Negotiations active:** 1 (PB-L-0051 MFD — vendor-panel onboarding; WhatsApp follow-up approved by owner,
   handoff ready, API rail verified down so nothing sent).
10. **Confirmed sales (verified payments only):** **0.**
11. **USDT received:** **$0.00.**
12. **Transaction hashes:** none matching invoices (10 historical wallet inflows $1,920.99 = owner's own deposits,
    unmatched, never revenue).
13. **Products sold:** none yet.
14. **Customers onboarded:** 0.
15. **Solutions delivered:** 0 (delivery starts only after on-chain verification per USDT policy).
16. **Outstanding payments (invoiced, unverified):** **$9,500.00** (PB-20261129-001 $6,400 + PB-20261129-002 $3,100,
    both MFD Services).
17. **Pending deliveries:** none (gated on payment verification).
18. **Lost opportunities:** 0 new. Dispatch-1 (7 bounces) already closed out post-mortem.
19. **Problems encountered:** Meta WhatsApp Cloud API rail down (both stored tokens dead; live KV connected=false,
    no WABA/Phone Number ID) — wa.me handoff delivered instead; 2 new leads' contact pages gate/timeout bot
    verification (Metropolitan, KW Saudi) — drafts on HOLD; DKIM still wildcard-empty (p=none makes it
    non-blocking but long-term reputation risk).
20. **Tomorrow's priorities:** see below.

**Targets: 3 sales / $1,000 — ACTUAL: 0 sales / $0.00 verified · GAP: full $1,000. Root cause honest split: the
funnel's first human reply (MFD) arrived same-day as dispatch-4 and a formal $9,500 quotation is out the door —
the gap is closing-cadence, not pipeline. Pipeline EV now ${ev_all:,} across {len(rows)} leads
(${ev_new:,} added tonight).**

### Tomorrow's top 5 priorities (2026-11-30)
1. **MFD thread advancement (follow-up due 2026-12-01):** watch for Ehsan's response to the $9,500 quotation;
   if silent by 12-01, send follow-up-1 (day-4 template adapted: one new proof point + walkthrough offer, no
   discount talk unless he asks, catalog floors respected).
2. **Release the two HOLD drafts:** verify a published inbox on-site for PB-L-0058 Metropolitan (alternate paths
   around the Cloudflare gate: careers/press pages, directory listings) and PB-L-0060 KW Saudi (contact page
   retry) — then stage dispatch-5 (PB-L-0059 SBC + the two) on owner approval, staying within the 40–60 daily cap.
3. **USDT watch every cycle** (`scripts/usdt_watch_1129.py`); if a ledger-matched payment lands, run the full
   verified-sale procedure: admin `/api/payments/usdt/verify`, flip ledger to paid-verified, record tx hash in CRM
   + report, draft payment confirmation + delivery checklist to the customer. THE verified-sale target stays live.
4. **Continue the README queue:** PB-L-0016 (retry fetch with different method), PB-L-0008, PB-L-0004/0007/0021,
   PB-L-0050 — inbox verification first, then drafts for the top-3 undrafted.
5. **Owner-side unblocks (agent-side ready, owner action needed):** WhatsApp rail fix (system-user token +
   whatsapp_business_messaging/business_management, WABA assignment, Phone Number ID → Integrations > Meta —
   4 steps in the handoff file) and DKIM real public key publication to replace the wildcard empty record.
"""
with open(REPORT, "a", encoding="utf-8") as f:
    f.write(REPORT_SEC)
print("report day-end section appended")
