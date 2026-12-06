#!/usr/bin/env python3
"""2026-11-29 cycle: append 11 researched leads (PB-L-0047..PB-L-0057) to the CRM CSV,
re-score PB-L-0032 / PB-L-0013 on newly verified facts, refresh PB-L-0033 notes.
Backup first; verify after. No stage changes, nothing sent."""
import csv, shutil, os

CRM = "/home/z/my-project/download/playbeat-sales-crm.csv"
BAK = "/home/z/my-project/download/playbeat-sales-crm.csv.bak-20261129"
shutil.copy2(CRM, BAK)

with open(CRM, newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    rows = list(reader)

assert fieldnames == ['leadId','businessName','industry','country','website','contactChannel',
                      'decisionMaker','productOfInterest','score','status','lastContacted',
                      'nextFollowUp','expectedValueUsd','notes'], fieldnames

# --- re-scores (facts verified 2026-11-29; documented in notes) ---
updates = {
    "PB-L-0032": {
        "score": "70",
        "notes": ("London prop firm (FTP London, 7 Bell Yard WC2A 2JR; 0333 090 9800): 60,000+ traders, "
                  "$19.5M+ paid out, traders in 180+ countries since 2021 (Trustpilot company profile, fetched 2026-11-29). "
                  "Reward splits from 80% scaling to 100%, rewards from day 0 then every 7 days, scaling to $5,000,000 simulated, "
                  "'2025 Best Instant Funding' (Funded Trader Awards) (fundedtradingplus.com/prop-trading-challenges/instant-funding snippet, 2026-11-29). "
                  "RE-SCORE 66->70: CEO contact channel newly verified - Trustpilot profile publishes 'reach our CEO directly at simon@fundedtradingplus.com' "
                  "plus info@fundedtradingplus.com (A14->A18); N24/B20/T8 unchanged. "
                  "NOTE: Trustpilot rating currently shown as 'unavailable due to a breach of guidelines' (fetched 2026-11-29) - the earlier "
                  "'Trustpilot Excellent' claim (2026-11-28 research) is RETIRED from the fact base and must not be quoted. "
                  "Payout + trader-performance ops at this scale fit FIN-ASSET (Digital Asset Market Dashboard). Scorecard N24/A18/B20/T8=70. "
                  "Sources: trustpilot.com/review/fundedtradingplus.com + fundedtradingplus.com snippets (2026-11-29); direct site fetch blocked by bot wall."),
    },
    "PB-L-0013": {
        "score": "67",
        "notes": ("B2B growth-marketing agency, founded 2016, teams in Toronto and Dubai (Growth Rhino - FZE, Dubai Digital Park, "
                  "Dubai Silicon Oasis, license 5882; Growth Rhino Inc, Mississauga ON) - site re-fetched 2026-11-29. 110+ B2B clients, "
                  "$20M+ pipeline sourced 'from conversations our team started', 35+ published case studies, started in cold email; "
                  "roster model: 'AI-native marketer' running ads/content/video/email/outbound/CRM from $10,000/month; 8,000+ brands scored "
                  "on 20+ data points in Clay; leadership publicly named (Ayhan K. Isaacs, fractional growth lead). "
                  "RE-SCORE 64->67: leadership named on site (A16->A18) and roster pricing verified (B17->B18); N24/T7 unchanged. "
                  "Site has pivoted its positioning from lead-gen to 'hire an AI-native marketer' - facts above supersede the 2026-11-25 research. "
                  "High-volume outbound + verification-layer ops fit LEAD-AUTO/CRM-SALES. Scorecard N24/A18/B18/T7=67. "
                  "Source: growthrhino.com (fetched 2026-11-29)."),
    },
    "PB-L-0033": {
        "notes": ("Outsourcing company (call centre + IT outsourcing) - RE-VERIFIED 2026-11-29: ibt.global headline 'No. 1 Outsourcing Company "
                  "Globally, 100M+ Interactions!'; offices Dubai (HQ, Al Shafar Tower 1 per Indeed company profile), Riyadh (Office 3, Bldg 9353, "
                  "Shaddad Al Fahri Farazdaq St, +966 115100509) and Cairo; info@ibt.global + +971 800 0160044 published on LinkedIn/Instagram. "
                  "Their product IS multichannel customer interactions, so an omnichannel inbox/CRM (email + WhatsApp + leads, CRM-OMNI) fits their "
                  "agent-desk stack. Score unchanged N24/A16/B16/T7=63. Sources: ibt.global + us.ibt.global snippets, Indeed, LinkedIn (2026-11-29); "
                  "direct site fetch blocked by bot wall."),
    },
}
changed = 0
for r in rows:
    if r["leadId"] in updates:
        r.update(updates[r["leadId"]]); changed += 1
assert changed == 3, changed

# --- 11 new leads, all stage Researched, qualified due 2026-11-30, nurture due 2026-12-01 ---
new_leads = [
 ["PB-L-0047","CFE Marketing Services","Lead Generation","US","cfemarketingservices.com",
  "jason@cfemarketingservices.com (published on site) + 'Book a Strategy Call'",
  "Email owner 'Jason' published (surname not shown); principal not fully named",
  "PB-SVC-LEAD-AUTO","66","Researched","","2026-11-30","3900",
  ("US B2B appointment-setting / outsourced-SDR / cold-email agency: US-based SDRs, typical program 40+ shown meetings/month, "
   "first meeting in first week, no-shows rebooked, month-to-month with 30-day notice (CFE-reported); 25 published case studies incl. "
   "500+ meetings (directory listing). Outbound at scale = contact-data verification/enrichment pain, the LEAD-AUTO ICP hook. "
   "Scorecard N24/A16/B18/T8=66. Sources: cfemarketingservices.com (fetched 2026-11-29: services + claims + email); "
   "cfemarketingservices.com/best listing snippet (case-study counts, 2026-11-29).")],
 ["PB-L-0048","Williams Luxury Homes","Real Estate (Luxury Boutique)","US","williamsluxuryhomes.com",
  "aaron@aaronauxier.com (published obfuscated on site) + phone 602.920.6297",
  "Aaron Auxier publicly identified (site contact + personal domain)",
  "PB-SVC-RE-PORTAL","65","Researched","","2026-11-30","3750",
  ("Scottsdale/Phoenix luxury boutique brokerage: full-time agents, multi-city listing coverage (Arcadia to Tempe, 40+ community pages), "
   "off-market + vacation rentals, Celeb & Sports division, in-house WLH Studios media and a WLH AI section. Per-listing lead routing and "
   "agent lead tracking across that footprint fit RE-PORTAL (multi-facet search, per-agent lead tracking). Scorecard N22/A18/B18/T7=65. "
   "Source: williamsluxuryhomes.com (fetched 2026-11-29).")],
 ["PB-L-0049","DevsData","Recruiting (Technology) / Dev Services","UK","devsdata.com",
  "manchester@devsdata.com + business@devsdata.com + general@ (all published)",
  "Not publicly named (published role inboxes + global office emails)",
  "PB-SVC-LEAD-AUTO","62","Researched","","2026-11-30","3900",
  ("Manchester IT-recruitment arm (50 Chancery Pl, Brown St, M2 2JG) of a dev-services firm founded 2015: 95,000 pre-vetted software engineers "
   "in database, 102+ clients worldwide, offices across Europe/LATAM (Amsterdam, Bulgaria, Romania, LATAM emails). Candidate-pipeline management "
   "at that scale fits LEAD-AUTO (discovery/enrichment/verification + CRM sync). Scorecard N22/A16/B17/T7=62. "
   "Source: devsdata.com/it-recruitment-manchester (fetched 2026-11-29).")],
 ["PB-L-0050","Private GP Services","Healthcare (Private GP Clinics)","UK","privategpservices.co.uk",
  "Website 'Book Online' + Contact page",
  "Not publicly named",
  "PB-SVC-CRM-SALES","61","Researched","","2026-11-30","4050",
  ("Private GP group with face-to-face clinics in Aberdeen, Chelmsford, Colchester and Leeds + video consultations, rated 4.9/5 by patients on "
   "Google, corporate services arm (weight loss, ADHD, menopause, travel clinic etc.). Multi-city appointment + enquiry routing with SLA timers "
   "fits CRM-SALES. Scorecard N23/A14/B16/T8=61. Source: privategpservices.co.uk (fetched 2026-11-29).")],
 ["PB-L-0051","MFD Services","Professional Services (Audit & Financial Consultancy)","Saudi Arabia","mfd-services.com",
  "info@mfd-services (published) + phone +966 54 865 6146",
  "Contact email/phone published (principal not named publicly)",
  "PB-SVC-BW-PORTAL","60","Researched","","2026-11-30","6400",
  ("Saudi business-solutions consultancy providing audit and financial consultancy services - client document exchange across engagements fits a "
   "gated client portal (BW-PORTAL: document vault, tickets, audit trail), same profile as PB-L-0016 Elevate (UAE). Scorecard N22/A15/B16/T7=60. "
   "Sources: mfd-services.com (fetched 2026-11-29, text extraction partial) + search snippet with contact details (2026-11-29).")],
 ["PB-L-0052","MP Real Estate Group","Real Estate (Luxury Boutique)","US","mp-realestate.com",
  "Website contact forms (property-worth + contact)",
  "Not publicly named (Meet the Team page exists)",
  "PB-SVC-RE-PORTAL","56","Researched","","2026-12-01","3750",
  ("Phoenix-metro full-service boutique brokerage, trusted since 1988, specialized in Arizona luxury real estate (Paradise Valley, Scottsdale, "
   "Phoenix-metro), notable sales + development sections, podcasts/media presence. Listing-driven lead flow + agent tracking fit RE-PORTAL. "
   "Scorecard N21/A14/B14/T7=56 (Nurture band). Sources: mp-realestate.com (fetched 2026-11-29) + search snippet (2026-11-29).")],
 ["PB-L-0053","Hawes & Co","Real Estate (Multi-office Agency)","UK","hawesandco.co.uk",
  "Website 'Book a valuation' + branch offices",
  "Not publicly named",
  "PB-SVC-RE-PORTAL","56","Researched","","2026-12-01","3750",
  ("South West London estate agency group: sales, lettings, landlord services (rent protection, repairs reporting) across multiple branch offices "
   "(Our Offices). Multi-branch listing ops + per-agent/per-branch lead tracking fit RE-PORTAL. Scorecard N22/A13/B14/T7=56 (Nurture band). "
   "Source: hawesandco.co.uk (fetched 2026-11-29).")],
 ["PB-L-0054","Arizona Luxury Partners","Real Estate (Boutique Team)","US","arizonaluxurypartners.com",
  "Website contact (team operates within RE/MAX Fine Properties, Scottsdale)",
  "Named senior advisors: Kyle Hermann, Cheryl Solano (+1) per team page",
  "PB-SVC-RE-AGENCY","54","Researched","","2026-12-01","1450",
  ("Boutique team of three senior advisors at RE/MAX Fine Properties in Scottsdale serving the luxury segment - principals publicly named "
   "(scorecard Authority strength) but a 3-person team inside a franchisor stack caps need/budget. Listing showcase + inquiry routing fit "
   "RE-AGENCY. Scorecard N18/A20/B10/T6=54 (Nurture band). Source: arizonaluxurypartners.com/our-values snippet (2026-11-29).")],
 ["PB-L-0055","Bennett & Hall","Real Estate (Independent Agency)","UK","bennett-hall.co.uk",
  "Website 'Book a valuation' + contact",
  "Not publicly named",
  "PB-SVC-RE-PORTAL","50","Researched","","2026-12-01","3750",
  ("North London independent estate agency: residential sales, lettings and property management with book-a-valuation funnel and property search. "
   "Listing + valuation-lead management fits RE-PORTAL; score capped because direct site verification was blocked by a bot wall (facts from search "
   "snippet only). Scorecard N20/A12/B12/T6=50 (Nurture band). Source: bennett-hall.co.uk search snippet (2026-11-29).")],
 ["PB-L-0056","Awan Estate and Builders","Real Estate","Pakistan","awanestateandbuilders.com",
  "Website contact",
  "Not publicly named",
  "PB-SVC-RE-AGENCY","48","Researched","","2026-12-01","1450",
  ("DHA Karachi agency claiming 10+ years of local expertise across DHA phases/sectors and society NOCs, 'verified listings only', curated "
   "houses/flats/plots incl. Phase 6. Listing showcase + WhatsApp inquiry routing fit RE-AGENCY; direct fetch failed (timeout), facts from search "
   "snippet only - score capped accordingly. Scorecard N20/A12/B10/T6=48 (Nurture band). Source: awanestateandbuilders.com search snippet "
   "(2026-11-29).")],
 ["PB-L-0057","Amersy Real Estate","Real Estate","Pakistan","amersyrealestate.com",
  "Website contact",
  "Not publicly named",
  "PB-SVC-RE-AGENCY","47","Researched","","2026-12-01","1450",
  ("Karachi real estate agency offering buying, selling, renting and investment solutions, active in DHA Phase 6. Listing-driven lead flow fits "
   "RE-AGENCY; direct fetch failed (timeout), facts from search snippet only - score capped accordingly. Scorecard N19/A12/B10/T6=47 (Nurture "
   "band). Source: amersyrealestate.com search snippet (2026-11-29).")],
]

ids = {r["leadId"] for r in rows}
for l in new_leads:
    assert l[0] not in ids, l[0]
    rows.append(dict(zip(fieldnames, l)))

with open(CRM, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=fieldnames)
    w.writeheader()
    w.writerows(rows)

# --- verify + totals ---
with open(CRM, newline="", encoding="utf-8-sig") as f:
    rows2 = list(csv.DictReader(f))
print(f"CRM rows after write: {len(rows2)} (was 46, appended {len(new_leads)})")
assert len(rows2) == 57
assert all(len(r) == 14 for r in rows2)
from collections import Counter
st = Counter(r["status"] for r in rows2)
print("status counts:", dict(st))
q = [r for r in rows2 if int(r["score"]) >= 60]
print(f"Qualified (>=60): {len(q)} of {len(rows2)}")
tot = sum(int(r['expectedValueUsd']) for r in rows2)
qev = sum(int(r['expectedValueUsd']) for r in q)
print(f"Total pipeline EV: ${tot:,}  |  Qualified EV: ${qev:,}")
print("Re-scored:", rows2[31]["leadId"], rows2[31]["score"], "|", rows2[12]["leadId"], rows2[12]["score"])
print("Backup at:", BAK)
