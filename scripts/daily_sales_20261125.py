#!/usr/bin/env python3
"""PlayBeat daily sales ops 2026-11-25: append researched leads to CRM CSV + catalog xlsx.
Follows 'Buyer Discovery & ICP' scorecard: Need 0-30 / Authority 0-25 / Budget 0-25 / Timing 0-20.
All leads: stage 'Researched', NO contact made. Sources recorded per lead."""
import csv, shutil, sys
import openpyxl

BASE = "/home/z/my-project/download"
CSV_PATH = f"{BASE}/playbeat-sales-crm.csv"
XLSX_PATH = f"{BASE}/PlayBeat-Commercial-Catalog.xlsx"

# (leadId, businessName, industry, country, website, contactChannel, decisionMaker,
#  productOfInterest, score, stage, lastContacted, nextFollowUp, expectedValueUsd, notes)
LEADS = [
    ("PB-L-0005", "Provident Estate", "Real Estate", "UAE", "providentestate.com",
     "info@providentestate.com (public) + website contact", "Contact email published on site (principal not named publicly)",
     "PB-SVC-RE-PORTAL / RE-MAPS", 70, "Researched", "", "2026-11-26", 3750,
     "Full-service Dubai agency (sales, rentals, snagging, conveyancing, mortgages, property management); signature listings from USD 5.4M - multi-desk operations imply workflow complexity; portal fits per-desk lead tracking. Scorecard N24/A18/B20/T8=70. Source: providentestate.com (site snippet, 2026-11-25)"),
    ("PB-L-0006", "Dacha Real Estate", "Real Estate", "UAE", "dacha.ae",
     "Website contact form", "Not publicly named",
     "PB-SVC-RE-PORTAL", 58, "Researched", "", "2026-11-28", 3750,
     "Dubai agency for prime sale/lease properties; quick-listing intake flow advertised; no map-search/agent-portal features visible. Scorecard N22/A15/B15/T6=58 (Nurture band). Source: dacha.ae (site snippet, 2026-11-25)"),
    ("PB-L-0007", "The London School of English", "Education", "UK", "londonschool.com",
     "Website contact form", "Not publicly named",
     "PB-SVC-EDU-LMS", 61, "Researched", "", "2026-11-26", 3600,
     "Established UK language school: immersive in-person classes + virtual 1:1 + on-demand corporate courses - multi-format delivery implies manual scheduling/enrolment ops; LMS would consolidate. Scorecard N22/A15/B18/T6=61. Source: londonschool.com (site snippet, 2026-11-25)"),
    ("PB-L-0008", "British Summer School", "Education", "UK", "britishsummerschool.co.uk",
     "Website contact / booking page", "Not publicly named",
     "PB-SVC-EDU-WEB", 62, "Researched", "", "2026-11-26", 1400,
     "Summer programmes for ages 6-17 hosted at British boarding schools; 'Book A Course' flow live and 2027 season page up - seasonal enrolment window is an active trigger. Scorecard N20/A15/B15/T12=62. Source: britishsummerschool.co.uk (site snippet, 2026-11-25)"),
    ("PB-L-0009", "Discovery Summer", "Education", "UK", "discoverysummer.com",
     "Website contact form", "Not publicly named",
     "PB-SVC-EDU-LMS", 65, "Researched", "", "2026-11-26", 3600,
     "British Council accredited multi-site summer schools (Benenden, Marymount, Winchester + London day courses) with bespoke 1:1/2:1 online classes - multi-site + online mix = complex ops; 2027 season live = planning window. Scorecard N22/A15/B16/T12=65. Source: discoverysummer.com (site snippet, 2026-11-25)"),
    ("PB-L-0010", "SKOLA", "Education", "UK", "skola.co.uk",
     "Website contact form", "Not publicly named",
     "PB-SVC-EDU-LMS", 62, "Researched", "", "2026-11-26", 3600,
     "BC-accredited English courses ages 5-17 since 1969 (London summer, Uppingham boarding, winter school 2027, online tutoring; from GBP 490/week) - multiple programmes = enrolment ops across sites. Scorecard N21/A15/B16/T10=62. Source: skola.co.uk (site snippet, 2026-11-25)"),
    ("PB-L-0011", "Lexis London", "Education", "UK", "lexislondon.com",
     "Website contact form", "Not publicly named",
     "PB-SVC-EDU-LMS", 50, "Researched", "", "2026-11-28", 3600,
     "British Council accredited school running online English courses; smaller operation, modest visible spend signals. Scorecard N18/A14/B12/T6=50 (Nurture band). Source: lexislondon.com (site snippet, 2026-11-25)"),
    ("PB-L-0012", "Digital Nexa", "Lead Generation", "UAE", "digitalnexa.com",
     "Website contact form", "Not publicly named",
     "PB-SVC-LEAD-AUTO", 66, "Researched", "", "2026-11-26", 3900,
     "Lead-generation agency selling qualified-lead services across Dubai/UAE - internal prospect ops are their product; LEAD-AUTO (discovery+enrichment+verification) matches their delivery stack. Scorecard N24/A16/B18/T8=66. Source: digitalnexa.com (site snippet, 2026-11-25)"),
    ("PB-L-0013", "Growth Rhino", "Lead Generation", "UAE", "growthrhino.com",
     "'Book a call' page", "Not publicly named",
     "PB-SVC-LEAD-AUTO", 64, "Researched", "", "2026-11-26", 3900,
     "B2B outbound lead-generation company in Dubai running outreach at scale with published case studies - high-volume pipeline ops fit LEAD-AUTO/CRM-SALES. Scorecard N24/A16/B17/T7=64. Source: growthrhino.com (site snippet, 2026-11-25)"),
    ("PB-L-0014", "Livecards.net", "E-Commerce", "Intl (HQ not published)", "livecards.net",
     "Website support/contact", "Not publicly named",
     "PB-SVC-EC-DIGI", 54, "Researched", "", "2026-11-28", 3600,
     "Digital codes marketplace (gift cards, games, software, subscriptions, mobile top-ups) with instant delivery - large catalog ops; automation already partly in place, need limited to supplier-sync/margin tooling. Scorecard N18/A14/B16/T6=54 (Nurture band). Source: livecards.net (site snippet, 2026-11-25)"),
    ("PB-L-0015", "Gameseal", "E-Commerce", "Intl (HQ not published)", "gameseal.com",
     "Website support/FAQ", "Not publicly named",
     "PB-SVC-EC-DIGI", 49, "Researched", "", "2026-11-28", 3600,
     "Consumer game-code store (80,000+ codes, 15-second delivery claim) - fulfillment already automated; weak visible need for platform work. Scorecard N15/A13/B15/T6=49 (Nurture band). Source: gameseal.com (site snippet, 2026-11-25)"),
    ("PB-L-0016", "Elevate Accounting & Auditing", "Professional Services (Accounting & Audit)", "UAE", "elevateauditing.com",
     "Website contact form", "Not publicly named",
     "PB-SVC-BW-PORTAL", 63, "Researched", "", "2026-11-26", 6400,
     "UAE audit/accounting/tax firm since 2013 serving Mainland, Free Zone and Financial Free Zone clients - client document exchange across jurisdictions fits a gated client portal (BW-PORTAL: document vault, tickets, audit trail). Scorecard N22/A15/B16/T10=63. Source: elevateauditing.com (site snippet, 2026-11-25)"),
    ("PB-L-0017", "A M A Global Auditing and Tax Consulting L.L.C", "Professional Services (Accounting & Audit)", "UAE", "amaaudit.com",
     "Info@amaaudit.com (published in DLD directory) + phone", "Contact email/phone published in official DLD directory",
     "PB-SVC-BW-CMS", 58, "Researched", "", "2026-11-28", 3100,
     "Dubai auditing & tax consulting firm listed in Dubai Land Department certified-auditors directory (official government source, 2026-11-25) - SME firm, site likely brochure-level; CMS upgrade entry point. Scorecard N20/A20/B12/T6=58 (Nurture band). Source: dubailand.gov.ae/en/eservices/certified-auditors"),
    ("PB-L-0018", "London Doctors Clinic", "Healthcare / Professional Services", "UK", "londondoctorsclinic.co.uk",
     "Website contact form", "Not publicly named",
     "PB-SVC-CRM-SALES", 63, "Researched", "", "2026-11-26", 4050,
     "Private GP chain: open up to 14h/day, 7 days/week, multiple locations, 15-60 minute appointments incl. online - multi-site appointment + enquiry routing fits CRM-SALES (ingestion, routing, SLA timers). Scorecard N23/A15/B18/T7=63. Source: londondoctorsclinic.co.uk (site snippet, 2026-11-25)"),
]

assert len(LEADS) == 14
# --- 1) Append to CRM CSV ---
with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.reader(f))
header, existing = rows[0], rows[1:]
print(f"CSV header: {header}")
print(f"Existing lead rows before append: {len(existing)}")
seen = {r[0] for r in existing if r}
assert not ({l[0] for l in LEADS} & seen), "duplicate lead IDs!"
with open(CSV_PATH, "a", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    for l in LEADS:
        w.writerow(l)
# verify
with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as f:
    after = list(csv.reader(f))
print(f"Rows after append (incl header): {len(after)}")
assert len(after) == 1 + len(existing) + 14

# --- 2) Mirror into catalog xlsx 'Pipeline Starter' sheet ---
shutil.copy(XLSX_PATH, XLSX_PATH + ".bak-20261125")
wb = openpyxl.load_workbook(XLSX_PATH)
ws = wb["Pipeline Starter"]
start = ws.max_row + 1
r = start
for l in LEADS:
    ws.cell(row=r, column=1, value=l[0])
    ws.cell(row=r, column=2, value=l[1])
    ws.cell(row=r, column=3, value=l[2])
    ws.cell(row=r, column=4, value=l[3])
    ws.cell(row=r, column=5, value=l[4])
    ws.cell(row=r, column=6, value=l[5])
    ws.cell(row=r, column=7, value=l[6])
    ws.cell(row=r, column=8, value=l[7])
    ws.cell(row=r, column=9, value=l[8])
    ws.cell(row=r, column=10, value=l[9])
    ws.cell(row=r, column=11, value=l[10])
    ws.cell(row=r, column=12, value=l[11])
    ws.cell(row=r, column=13, value=l[12])
    ws.cell(row=r, column=14, value=l[13])
    r += 1
wb.save(XLSX_PATH)
wb2 = openpyxl.load_workbook(XLSX_PATH, data_only=True)
ws2 = wb2["Pipeline Starter"]
ids = [ws2.cell(row=i, column=1).value for i in range(3, ws2.max_row + 1)]
print(f"Pipeline Starter rows now: {len([i for i in ids if i])}: {ids}")

# --- 3) Summary stats ---
scores = [(l[1], l[8], l[12]) for l in LEADS]
qualified = [s for s in scores if s[1] >= 60]
nurture = [s for s in scores if s[1] < 60]
ev_total = sum(s[2] for s in scores)
ev_q = sum(s[2] for s in qualified)
print(f"\nNew leads: {len(LEADS)} | Qualified(>=60): {len(qualified)} | Nurture(<60): {len(nurture)}")
print(f"Expected value pipeline added: ${ev_total:,} (qualified portion ${ev_q:,})")
print("Qualified leads:", ", ".join(f"{n}={sc}" for n, sc, _ in qualified))
print("Nurture leads:", ", ".join(f"{n}={sc}" for n, sc, _ in nurture))
