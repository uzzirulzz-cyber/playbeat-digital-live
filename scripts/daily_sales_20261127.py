#!/usr/bin/env python3
"""PlayBeat daily sales ops 2026-11-27 (cycle 3).
1) Reconcile: the 2026-11-25 append (PB-L-0005..0018) did NOT persist in the CRM CSV or the
   Pipeline Starter sheet. Re-apply those 14 leads VERBATIM from scripts/daily_sales_20261125.py
   (parsed via AST, never executed twice).
2) Append 13 NEW researched leads (PB-L-0019..0031) from public sources, all with source URLs.
3) Mirror both blocks into the catalog xlsx 'Pipeline Starter' sheet below existing content.
Scorecard: Need 0-30 / Authority 0-25 / Budget 0-25 / Timing 0-20. Stage: Researched, NO contact.
"""
import ast, csv, shutil, sys
import openpyxl

BASE = "/home/z/my-project/download"
CSV_PATH = f"{BASE}/playbeat-sales-crm.csv"
XLSX_PATH = f"{BASE}/PlayBeat-Commercial-Catalog.xlsx"

# ---- 1) Recover the 2026-11-25 lead list from the old script via AST (safe: no exec) ----
tree = ast.parse(open("/home/z/my-project/scripts/daily_sales_20261125.py", encoding="utf-8").read())
leads_1125 = None
for node in tree.body:
    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "LEADS":
        leads_1125 = ast.literal_eval(node.value)
assert leads_1125 and len(leads_1125) == 14, "failed to parse 11-25 LEADS"
print(f"Parsed 14 leads from daily_sales_20261125.py: {leads_1125[0][0]}..{leads_1125[-1][0]}")

# ---- 2) Today's NEW leads (researched 2026-11-27, public sources only) ----
# (leadId, businessName, industry, country, website, contactChannel, decisionMaker,
#  productOfInterest, score, stage, lastContacted, nextFollowUp, expectedValueUsd, notes)
LEADS = [
    ("PB-L-0019", "Blue Guardian", "FinTech / Prop Trading", "UAE", "blueguardian.com",
     "Website live chat + contact page (blueguardian.com/contact-us)",
     "Not publicly named (UAE entity: Iconic Exchange FZCO, IFZA Business Park, Dubai)",
     "PB-SVC-FIN-ASSET", 67, "Researched", "", "2026-11-28", 3900,
     "Prop trading firm (simulated-trading evaluations): instant funding to $400K claim, 100K+ active traders, $48M+ total payouts, affiliates + Buy-Now-Pay-Later programs, Trustpilot presence (2,190 reviews). Trader-performance/payout ops run on third-party platforms per their own site - a digital asset market dashboard (FIN-ASSET: market + performance analytics) fits their scale. Scorecard N24/A15/B20/T8=67. Sources: blueguardian.com, blueguardian.com/about-us, blueguardian.com/contact-us (fetched 2026-11-27); financemagnates.com prop-trading UAE review (2024-06-30)."),
    ("PB-L-0020", "Keystone Tutors", "Education (Private Tutoring)", "UK", "keystonetutors.com",
     "Website contact form", "Not publicly named on public pages",
     "PB-SVC-CRM-SALES", 64, "Researched", "", "2026-11-28", 4050,
     "Self-described UK's leading private tutoring company, London + online; matches tutors to families across school entrance, GCSE/A-Level etc. High enquiry volume + tutor-client matching + session coordination = enquiry ingestion and routing pain (CRM-SALES: pipeline, routing, SLA timers). Scorecard N22/A14/B20/T8=64. Source: keystonetutors.com (site snippet, 2026-11-27)."),
    ("PB-L-0021", "Masterpiece Property", "Real Estate", "UAE", "mpinv.ae",
     "Website contact + ADREC-registered agency listing",
     "Not publicly named", "PB-SVC-RE-PORTAL", 61, "Researched", "", "2026-11-28", 3750,
     "ADREC-registered Abu Dhabi agency: off-plan + ready apartments/villas/townhouses from Aldar, Modon, Sobha; agents guide search-to-handover incl. ROI analysis, mortgage support, post-handover property management - multi-desk operations need per-desk lead tracking. Scorecard N24/A14/B15/T8=61. Source: mpinv.ae (site snippet, 2026-11-27)."),
    ("PB-L-0022", "REN Real Estate", "Real Estate", "UAE", "renrealestate.ae",
     "info@ren-properties.com (published on site) + website form",
     "Contact email published on site (principal not named publicly)",
     "PB-SVC-RE-PORTAL", 61, "Researched", "", "2026-11-28", 3750,
     "Abu Dhabi brokerage on Al Reem Island: launches, resale, rentals and commercial; off-plan from Aldar, Modon, Taraf, Sobha - multi-line listing volume across master developers needs portal + per-agent tracking. Scorecard N22/A17/B14/T8=61. Source: renrealestate.ae (site snippet, 2026-11-27)."),
    ("PB-L-0023", "Leads Dubai", "Lead Generation", "UAE", "leadsdubai.com",
     "Website contact + LinkedIn company page (ae.linkedin.com/company/leads-dubai)",
     "Not publicly named", "PB-SVC-LEAD-AUTO", 63, "Researched", "", "2026-11-28", 3900,
     "Lead-generation company: qualified B2B/B2C leads via Google Ads, SEO, Meta Ads, email, SMS and direct outreach - their delivery stack is exactly prospect discovery + enrichment + verification (LEAD-AUTO). Scorecard N24/A15/B16/T8=63. Sources: leadsdubai.com (site snippet, 2026-11-27); LinkedIn company page snippet."),
    ("PB-L-0024", "Gravity Real Estate", "Real Estate", "UAE", "gravity-re.com",
     "Website contact form", "Not publicly named", "PB-SVC-RE-AGENCY", 55, "Researched", "", "2026-11-30", 1450,
     "Abu Dhabi agency claiming 15+ years in UAE market, 'leading real estate agency' positioning; brochure-style site, weak visible portal features. Scorecard N20/A14/B15/T6=55 (Nurture band). Source: gravity-re.com (site snippet, 2026-11-27)."),
    ("PB-L-0025", "GSL (Global Shipping & Logistics)", "Logistics / Freight Forwarding", "UAE", "gsldubai.com",
     "Website contact form", "Not publicly named", "PB-SVC-CRM-DASH", 55, "Researched", "", "2026-11-30", 1700,
     "Freight forwarder in Dubai since 1975: sea, air, land freight + customs clearance + warehousing - long-running operations with quotation and shipment-status flows that a CRM dashboard would centralise. Scorecard N20/A14/B15/T6=55 (Nurture band). Source: gsldubai.com (site snippet, 2026-11-27)."),
    ("PB-L-0026", "Bluebell Shipping", "Logistics / Freight Forwarding", "UAE", "bluebellshipping.com",
     "Website contact form", "Not publicly named", "PB-SVC-AUTO-WF", 54, "Researched", "", "2026-11-30", 1450,
     "International shipping & freight forwarding Dubai/UAE (also Sudan corridors), 24/7 marine & container services - manual cross-app coordination likely; workflow automation entry point. Scorecard N20/A13/B14/T7=54 (Nurture band). Source: bluebellshipping.com (site snippet, 2026-11-27)."),
    ("PB-L-0027", "Aspire Leadership", "Education (Corporate L&D)", "UK", "aspire-leadership.co.uk",
     "Website contact form", "Not publicly named", "PB-SVC-EDU-LMS", 58, "Researched", "", "2026-11-30", 3600,
     "CPD-accredited leadership development: public courses + tailored in-house programmes (senior leadership, line management, communication, presentation, influencing) - dual delivery modes = enrolment + certificate ops an LMS consolidates. Scorecard N22/A14/B15/T7=58 (Nurture band). Source: aspire-leadership.co.uk (site snippet, 2026-11-27)."),
    ("PB-L-0028", "Aeon & Trisl", "Real Estate", "Pakistan", "aeontrisl.pk",
     "Website contact page", "Not publicly named", "PB-SVC-RE-AGENCY", 53, "Researched", "", "2026-11-30", 1450,
     "Real estate agency positioned as leading agency in DHA Karachi: sales + rentals (tenant placement) - PK is a priority geography in the ICP sheet; modest visible tech spend. Scorecard N22/A13/B12/T6=53 (Nurture band). Source: aeontrisl.pk (site snippet, 2026-11-27)."),
    ("PB-L-0029", "DHA 360", "Real Estate (Property Portal)", "Pakistan", "dha360.pk",
     "Website contact", "Not publicly named", "PB-SVC-RE-MAPS", 51, "Researched", "", "2026-11-30", 7900,
     "Self-described official marketplace for buying/selling properties across DHA areas in Pakistan, connecting buyers and verified owners - already portal-based; map search + agent portals are the upgrade path but need signals are limited. Scorecard N18/A13/B12/T8=51 (Nurture band). Source: dha360.pk (site snippet, 2026-11-27)."),
    ("PB-L-0030", "Jupiter Specialty Medical Center", "Healthcare", "UAE", "jupiterclinics.com",
     "Website online booking + contact", "Not publicly named", "PB-SVC-CRM-SALES", 56, "Researched", "", "2026-11-30", 4050,
     "Multi-branch specialty clinic (Karama, Nahda, Qusais) with online appointment booking, departments and health packages - enquiry routing + follow-up across branches fits CRM-SALES. Scorecard N22/A13/B15/T6=56 (Nurture band). Source: jupiterclinics.com (site snippet, 2026-11-27)."),
    ("PB-L-0031", "Dubai London Clinics & Hospitals", "Healthcare", "UAE", "dubailondonhospital.com",
     "Website booking + phone 800 352", "Not publicly named", "PB-SVC-CRM-SALES", 57, "Researched", "", "2026-11-30", 4050,
     "Longest-standing private healthcare group in Jumeirah (self-description), clinics + hospital with appointment booking by web and call centre - patient enquiry routing + SLA follow-up fits CRM-SALES. Scorecard N22/A13/B16/T6=57 (Nurture band). Source: dubailondonhospital.com (site snippet, 2026-11-27)."),
]
assert len(LEADS) == 13

# ---- 3) Append to CRM CSV (dedupe by ID) ----
with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.reader(f))
header, existing = rows[0], [r for r in rows[1:] if r]
seen = {r[0] for r in existing if r}
restore = [l for l in leads_1125 if l[0] not in seen]
fresh = [l for l in LEADS if l[0] not in seen]
dupes = ({l[0] for l in leads_1125} | {l[0] for l in LEADS}) & seen
if dupes:
    print(f"Skipping already-present IDs: {sorted(dupes)}")
with open(CSV_PATH, "a", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    for l in restore + fresh:
        w.writerow(l)
with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as f:
    after = list(csv.reader(f))
data = [r for r in after[1:] if r]
print(f"CSV rows after write: {len(data)} data rows (was {len(existing)}) — restored {len(restore)}, added {len(fresh)}")
assert len(data) == len(existing) + len(restore) + len(fresh)

# ---- 4) Mirror into catalog xlsx 'Pipeline Starter' (append below existing content) ----
shutil.copy(XLSX_PATH, XLSX_PATH + ".bak-20261127")
wb = openpyxl.load_workbook(XLSX_PATH)
ws = wb["Pipeline Starter"]
r = ws.max_row + 2
ws.cell(row=r, column=1, value="2026-11-27 cycle — restored PB-L-0005..0018 (2026-11-25 append did not persist; data re-applied verbatim from scripts/daily_sales_20261125.py) + 13 new leads (sources in Notes)")
r += 1
for l in leads_1125 + LEADS:
    for c, v in enumerate(l, start=1):
        ws.cell(row=r, column=c, value=v)
    r += 1
wb.save(XLSX_PATH)
wb2 = openpyxl.load_workbook(XLSX_PATH, data_only=True)
ws2 = wb2["Pipeline Starter"]
ids = [ws2.cell(row=i, column=1).value for i in range(1, ws2.max_row + 1) if ws2.cell(i, 1).value and str(ws2.cell(i, 1).value).startswith("PB-L-")]
print(f"Pipeline Starter lead rows now: {len(ids)} ({ids[0]}..{ids[-1]})")

# ---- 5) Pipeline stats ----
all_leads = existing + restore + fresh
scores = [(l[1], int(l[8]), float(l[12])) for l in all_leads]
qualified = [s for s in scores if s[1] >= 60]
nurture = [s for s in scores if 40 <= s[1] < 60]
print(f"\nTotal leads: {len(all_leads)} | Qualified(>=60): {len(qualified)} | Nurture(40-59): {len(nurture)}")
print(f"Total pipeline EV: ${sum(s[2] for s in scores):,.0f} | Qualified EV: ${sum(s[2] for s in qualified):,.0f}")
print("Qualified:", ", ".join(f"{n}={sc}" for n, sc, _ in sorted(qualified, key=lambda x: -x[1])))
print("New qualified today:", ", ".join(f"{l[1]}={l[8]}" for l in LEADS if l[8] >= 60))
