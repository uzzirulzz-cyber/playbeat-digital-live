#!/usr/bin/env python3
"""PlayBeat daily sales ops 2026-11-28 (cycle 4).
Append 15 NEW researched leads (PB-L-0032..0046) from public sources (recorded URLs), stage
Researched, NO contact made. Focus: untouched ICP geographies (Australia, US, Pakistan education)
and lines (legal, BPO/recruiting, more prop trading). Mirrors into xlsx Pipeline Starter (col-B
layout to match the sheet's table). Scorecard: Need 0-30 / Authority 0-25 / Budget 0-25 / Timing 0-20.
"""
import csv, shutil
import openpyxl

BASE = "/home/z/my-project/download"
CSV_PATH = f"{BASE}/playbeat-sales-crm.csv"
XLSX_PATH = f"{BASE}/PlayBeat-Commercial-Catalog.xlsx"

# (leadId, businessName, industry, country, website, contactChannel, decisionMaker,
#  productOfInterest, score, stage, lastContacted, nextFollowUp, expectedValueUsd, notes)
LEADS = [
    ("PB-L-0032", "Funded Trading Plus", "FinTech / Prop Trading", "UK", "fundedtradingplus.com",
     "Website contact + Trustpilot business presence",
     "Not publicly named (site lists London office: 30 Old Bailey, EC4M 7AU)",
     "PB-SVC-FIN-ASSET", 66, "Researched", "", "2026-11-29", 3900,
     "London-based prop firm: 60K+ traders, 19.5M+ trader rewards claimed, 90% splits, weekly rewards, Trustpilot 'Excellent' - payout and trader-performance ops at this scale fit a digital asset market dashboard (FIN-ASSET: market + performance analytics). Scorecard N24/A14/B20/T8=66. Sources: fundedtradingplus.com (site snippet, 2026-11-28); Trustpilot rating snippet."),
    ("PB-L-0033", "IBT", "BPO / Outsourcing", "UAE", "ibt.global",
     "info@ibt.global (published on site) + phone +971 800 0160044",
     "Contact email published on site (principal not named publicly)",
     "PB-SVC-CRM-OMNI", 63, "Researched", "", "2026-11-29", 8450,
     "Outsourcing company (call center + IT outsourcing, UAE hub) claiming 100M+ interactions - their product IS multichannel customer interactions, so an omnichannel inbox/CRM (email + WhatsApp + leads, CRM-OMNI) fits their agent-desk stack. Scorecard N24/A16/B16/T7=63. Source: ibt.global (site snippet, 2026-11-28)."),
    ("PB-L-0034", "DJ Jones Real Estate", "Real Estate", "Australia", "dijones.com.au",
     "home@dijones.com.au (published on site) + phone",
     "Contact email published on site; leadership team page exists",
     "PB-SVC-RE-PORTAL", 59, "Researched", "", "2026-12-01", 3750,
     "Sydney/NSW full-service agency: sales, investment & property management, commercial, developments; already runs tenant + landlord portals = visible tech spend; upgrade path: per-agent lead tracking + developments pipeline. Scorecard N22/A15/B16/T6=59 (Nurture band, 1pt under). Source: dijones.com.au (site navigation/content, 2026-11-28)."),
    ("PB-L-0035", "Sydney Property Realtor", "Real Estate", "Australia", "sydneyrealtor.com.au",
     "Website contact form", "Not publicly named", "PB-SVC-RE-AGENCY", 53, "Researched", "", "2026-12-01", 1450,
     "Award-winning leasing, property management and sales agency across Western Sydney (Wentworthville to Hills); brochure-style site, no visible portal features. Scorecard N20/A13/B13/T7=53 (Nurture band). Source: sydneyrealtor.com.au (site snippet, 2026-11-28)."),
    ("PB-L-0036", "Growing Stars", "Education (Online Tutoring)", "US", "growingstars.com",
     "Website contact form", "Not publicly named", "PB-SVC-EDU-LMS", 56, "Researched", "", "2026-12-01", 3600,
     "1:1 online tutoring company for US K-12: AP, IB, IGCSE, SAT/ACT prep, college subjects and coding courses - multi-program scheduling + tutor allocation across curricula fits an LMS consolidation. Scorecard N22/A13/B15/T6=56 (Nurture band). Source: growingstars.com (site snippet, 2026-11-28)."),
    ("PB-L-0037", "Jasem Alhammadi Advocates & Legal Consultants", "Legal Services", "UAE", "lawservice.ae",
     "Website contact form", "Not publicly named", "PB-SVC-BW-CORP", 51, "Researched", "", "2026-12-01", 1400,
     "Dubai law firm covering civil, commercial, labour and real estate matters; brochure-level site - entry point is a professional corporate site with case-intake routing (BW-CORP). Listed in the official Dubai Legal Affairs Department directory ecosystem (legal.dubai.gov.ae) as source context. Scorecard N18/A14/B12/T7=51 (Nurture band). Sources: lawservice.ae (site snippet, 2026-11-28); legal.dubai.gov.ae directory."),
    ("PB-L-0038", "ACOUP", "BPO / Outsourcing", "UAE", "acoup.com",
     "Website contact form", "Not publicly named", "PB-SVC-CRM-DASH", 55, "Researched", "", "2026-12-01", 1700,
     "Managed BPO and call-center outsourcing in the UAE (customer service to helpdesk operations) - client SLAs and ticket flow suit a CRM dashboard for ops visibility. Scorecard N22/A13/B14/T6=55 (Nurture band). Source: acoup.com (site snippet, 2026-11-28)."),
    ("PB-L-0039", "Synergi", "BPO / Shared Services", "UAE / Gulf", "synergibpo.com",
     "Website contact form", "Not publicly named", "PB-SVC-CRM-DASH", 56, "Researched", "", "2026-12-01", 1700,
     "Runs finance, HR, procurement, marketing and technology functions through BPO, consulting and shared services across the Gulf and beyond - multi-function client ops need consolidated dashboards. Scorecard N22/A13/B15/T6=56 (Nurture band). Source: synergibpo.com (site snippet, 2026-11-28)."),
    ("PB-L-0040", "Hexwired Recruitment", "Recruiting (Technology)", "UK", "hexwired.com",
     "Website contact form", "Not publicly named", "PB-SVC-LEAD-AUTO", 53, "Researched", "", "2026-12-01", 3900,
     "Specialist technology recruitment agency in London (software + electronics) - candidate sourcing/enrichment/verification is their daily workflow (LEAD-AUTO fits the sourcing desk). Scorecard N20/A13/B14/T6=53 (Nurture band). Source: hexwired.com (site snippet, 2026-11-28)."),
    ("PB-L-0041", "Aspire London", "Recruiting (Technology)", "UK", "weareaspire.com",
     "Website contact form", "Not publicly named", "PB-SVC-CRM-SALES", 55, "Researched", "", "2026-12-01", 4050,
     "Tech recruitment agency; site reports 'an uplift in the appetite to hire software engineers, web developers, IT specialists' - hiring-demand trigger (timing) plus pipeline-volume pain (CRM-SALES). Scorecard N20/A13/B14/T8=55 (Nurture band). Source: weareaspire.com/disciplines/tech (site snippet, 2026-11-28)."),
    ("PB-L-0042", "Elite Tutoring College", "Education (Tutoring)", "Australia", "hsc-tutoring.com.au",
     "Website contact form", "Not publicly named", "PB-SVC-EDU-LMS", 52, "Researched", "", "2026-12-01", 3600,
     "HSC and IB specialists (NSW): personalised tutoring for secondary Y7-12 and primary Y4-6, incl. online learning page - multi-subject + multi-year scheduling fits LMS consolidation. Scorecard N20/A13/B13/T6=52 (Nurture band). Source: hsc-tutoring.com.au (+ /learning-online.php, site snippets, 2026-11-28)."),
    ("PB-L-0043", "Evolutionary Tutors", "Education (Tutoring)", "Australia", "evolutionarytutors.com.au",
     "Website contact / matching form", "Not publicly named", "PB-SVC-EDU-WEB", 53, "Researched", "", "2026-12-01", 1400,
     "Sydney 1-on-1 HSC tutoring, 'award-winning', 200+ five-star reviews, NESA-criteria-based matching flow - matching + enquiry volume is the web/course-site upgrade path (EDU-WEB). Scorecard N20/A13/B14/T6=53 (Nurture band). Source: evolutionarytutors.com.au (site snippet, 2026-11-28)."),
    ("PB-L-0044", "Project Academy", "Education (Tutoring)", "Australia", "projectacademy.nsw.edu.au",
     "Website contact form", "Not publicly named", "PB-SVC-EDU-LMS", 56, "Researched", "", "2026-12-01", 3600,
     "HSC college (Y11-12 Maths, Chemistry, Physics, Biology, Economics, English) with unlimited tutorials, 99+ ATAR tutors and state-ranking claims - high-touch academy ops across subjects = LMS with attendance/grading. Scorecard N22/A13/B15/T6=56 (Nurture band). Source: projectacademy.nsw.edu.au (site snippet, 2026-11-28)."),
    ("PB-L-0045", "Teachers Online Tuition Academy", "Education (Online Tuition)", "Pakistan", "teachersonlinetuition.pk",
     "Website contact form", "Not publicly named", "PB-SVC-EDU-LMS", 50, "Researched", "", "2026-12-01", 3600,
     "Live online tuition across Pakistan (Lahore, Karachi etc.) for Matric, O Level and A Level, all subjects - live-class scheduling + student management is the LMS entry point; modest visible spend signals. Scorecard N20/A12/B11/T7=50 (Nurture band). Source: teachersonlinetuition.pk (site snippet, 2026-11-28)."),
    ("PB-L-0046", "Vasaga Studio", "Digital Agency", "UAE", "vasagastudio.com",
     "Website contact form", "Not publicly named", "PB-WL-CRM", 51, "Researched", "", "2026-12-01", 2400,
     "Boutique digital agency in Dubai delivering websites, e-commerce platforms and AI solutions for UAE businesses - delivery-agency angle like Digital Nexa: white-label CRM platform (PB-WL-CRM) as a resellable client product. Scorecard N20/A13/B12/T6=51 (Nurture band). Source: vasagastudio.com/about.html (site snippet, 2026-11-28)."),
]
assert len(LEADS) == 15

# ---- Append to CRM CSV (dedupe by ID) ----
with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.reader(f))
existing = [r for r in rows[1:] if r]
seen = {r[0] for r in existing if r}
fresh = [l for l in LEADS if l[0] not in seen]
dupes = {l[0] for l in LEADS} & seen
if dupes:
    print(f"Skipping already-present IDs: {sorted(dupes)}")
with open(CSV_PATH, "a", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    for l in fresh:
        w.writerow(l)
with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as f:
    after = list(csv.reader(f))
data = [r for r in after[1:] if r]
assert all(len(r) == 14 for r in data), "CSV row width broken"
print(f"CSV rows after write: {len(data)} data rows (was {len(existing)}) — added {len(fresh)}")
assert len(data) == len(existing) + len(fresh)

# ---- Mirror into xlsx Pipeline Starter (col-B layout matching sheet table) ----
shutil.copy(XLSX_PATH, XLSX_PATH + ".bak-20261128")
wb = openpyxl.load_workbook(XLSX_PATH)
ws = wb["Pipeline Starter"]
r = ws.max_row + 2
ws.cell(row=r, column=2, value="2026-11-28 cycle — 15 new leads (sources in Notes)")
r += 1
for l in LEADS:
    for c, v in enumerate(l, start=2):  # sheet table starts at column B
        ws.cell(row=r, column=c, value=v)
    r += 1
wb.save(XLSX_PATH)
wb2 = openpyxl.load_workbook(XLSX_PATH, data_only=True)
ws2 = wb2["Pipeline Starter"]
ids = [(i, ws2.cell(i, 2).value) for i in range(1, ws2.max_row + 1)
       if ws2.cell(i, 2).value and str(ws2.cell(i, 2).value).startswith("PB-L-")]
print(f"Pipeline Starter lead rows: {len(ids)} ({ids[0][1]}..{ids[-1][1]})")

# ---- Pipeline stats ----
all_leads = existing + fresh
scores = [(l[1], int(l[8]), float(l[12])) for l in all_leads]
qualified = [s for s in scores if s[1] >= 60]
nurture = [s for s in scores if 40 <= s[1] < 60]
print(f"\nTotal leads: {len(all_leads)} | Qualified: {len(qualified)} | Nurture: {len(nurture)}")
print(f"Pipeline EV: ${sum(s[2] for s in scores):,.0f} | Qualified EV: ${sum(s[2] for s in qualified):,.0f}")
print("New qualified today:", ", ".join(f"{l[1]}={l[8]}" for l in LEADS if l[8] >= 60))
