#!/usr/bin/env python3
"""2026-12-03 daily cycle: append 13 researched leads (PB-L-0085..0097) to the CRM CSV.
Every row is a real company with public info; source URLs + score components recorded in notes.
No fields invented: scores follow the catalog scorecard (Need 0-30 / Authority 0-25 / Budget 0-25 / Timing 0-20)."""
import csv

P = '/home/z/my-project/download/playbeat-sales-crm.csv'
DUE = '2026-12-03'
COMP = 'public business info only; no bulk harvesting; opt-out honored on request'

rows_new = [
    dict(businessName='Telezer', industry='BPO / Contact Center Outsourcing', country='UAE (Dubai Silicon Oasis) + US (Fremont, CA)',
         website='https://www.telezer.com', contactChannel='info@telezer.com + (+971) 56 451 8180 + (+1) 888 465 5577 + WhatsApp (all published on site, fetched 2026-12-03)',
         decisionMaker='Not publicly named; direct lines published',
         productOfInterest='PB-SVC-CRM-OMNI (Omnichannel CRM, $8,450 intl list)',
         score=63, notes='ICP: CRM & Operations/Omnichannel. Source: telezer.com/contact-center-bpo-uae (fetched 2026-12-03): 36,000+ inbound calls answered a day and 2.3M+ outbound in a single day (company claims); voice, chat, email + WhatsApp AI bots with human handover; 3 markets (US, India, UAE); agent teams sized 1 to 200+; operating since 2017; support window Mon-Sat 10:00-19:00 IST / 08:00-18:00 ET. Hook: enquiry-to-pipeline loop for their own B2B desks. Score: Need 22 (multi-channel high-volume ops; own enquiry handling runs via email/WhatsApp + web forms) + Authority 13 (no named principal; direct lines published) + Budget 18 (multi-country operations, scale claims) + Timing 10 (active scaling claims, no dated trigger). Compliance: ' + COMP),
    dict(businessName='RealProperty.pk', industry='Real Estate Portal', country='Pakistan (49 cities)',
         website='https://www.realproperty.pk', contactChannel='support@realproperty.pk (published on site, fetched 2026-12-03)',
         decisionMaker='Not publicly named; support address published',
         productOfInterest='PB-SVC-RE-PORTAL (Property Listing Portal + Admin, $3,750 intl list)',
         score=62, notes='ICP: Real Estate (portals). Source: realproperty.pk/all-locations-pakistan-houses-sale.html (fetched 2026-12-03): 49 cities, 3,746 houses-for-sale listings; search by city/type/size/area + Maps nav; agents join free ("Join thousands of verified owners and agents ... it is free"). Hook: per-agent lead tracking + submission dashboards for thousands of agent accounts. Score: Need 24 (3,746 listings across 49 cities; discovery is filter/map based; no per-agent lead tracking visible publicly) + Authority 13 (support@ published; no named principal) + Budget 15 (nationwide portal live) + Timing 10 (no dated trigger). Compliance: ' + COMP),
    dict(businessName='Retailo', industry='B2B E-Commerce Marketplace', country='Saudi Arabia (Riyadh HQ)',
         website='https://retailo.co', contactChannel='Website contact (email not published; verify before send)',
         decisionMaker='Founders named in press coverage (menabytes.com); not individually verified this cycle',
         productOfInterest='PB-SVC-EC-MULTI (Multi-category Marketplace + Admin, $7,000 intl list)',
         score=62, notes='ICP: E-Commerce/marketplaces. Sources: retailo.co (B2B marketplace serving kiryana/baqala and SME retailers); menabytes.com/retailo-seed ($6.7M seed, reported largest Saudi seed round at the time); agfundernews.com/retailo-raises-36m-series-a ($36M Series A); cbinsights.com (founded 2020, Riyadh HQ). Score: Need 12 (runs its own platform with in-house product function; build need not evidenced publicly) + Authority 15 (founders named in press; not individually verified) + Budget 25 ($36M Series A, press-verified) + Timing 10 (growth stage; no fresh dated trigger). Note: NOT drafted this cycle despite score tie with PB-L-0086 - need component materially lower (12 vs 24); an EC-MULTI pitch would misfire against their in-house platform. Compliance: ' + COMP),
    dict(businessName='Corporate Training Hub', industry='Corporate Training / L&D', country='UAE (Dubai; delivers UAE/KSA/MENA)',
         website='https://www.corporatetraininghub.com', contactChannel='enquiries@corporatetraininghub.com (published on site; search result 2026-12-03; verify before send)',
         decisionMaker='Not publicly named; enquiry address published',
         productOfInterest='PB-SVC-EDU-LMS (Learning Management System, $3,600 intl list)',
         score=61, notes='ICP: Education/corporate L&D. Source: corporatetraininghub.com/courses/leadership/change-management.html (fetched 2026-12-03 via search): Dubai-based, delivers training across UAE, KSA and MENA; course catalogue browsed publicly; enquiries handled by email + published phone. Hook: cohort scheduling, learner portal, verifiable certificates. Score: Need 22 (courses sold via email/phone; no learner portal visible publicly) + Authority 15 (direct enquiry email published; principal not named) + Budget 16 (paid professional programs, multi-country) + Timing 8 (no dated trigger). Compliance: ' + COMP),
    dict(businessName='Fichte & Co', industry='Legal Services', country='UAE (Dubai, Rolex Tower, Sheikh Zayed Road)',
         website='https://fichtelegal.com', contactChannel='info@fichtelegal.com + +971 4 435 7577 (published on site contact page, fetched via search 2026-12-03)',
         decisionMaker='Jasmin Fichte, Founder (public via Legal 500 firm profile)',
         productOfInterest='PB-SVC-BW-PORTAL (Custom Multi-page Business Portal, $6,400 intl list)',
         score=61, notes='ICP: Business Websites & Portals (professional firms). Sources: fichtelegal.com + /contact-us (founded in Dubai 2005; 25+ dual-qualified lawyers claim on site); legal500.com firm profile (established by Jasmin Fichte 2005, full-service); iclg.com (practice areas incl. maritime, corporate, real estate). Hook: client intake/self-service portal + consultation routing. Score: Need 15 (intake via email/phone; no client self-service publicly visible; pain not publicly demonstrated) + Authority 20 (founder identified and reachable) + Budget 18 (Legal 500 & Chambers-recognized firm) + Timing 8 (no dated trigger). Compliance: ' + COMP),
    dict(businessName='NOVA Finance (Viva Finance (Private) Limited)', industry='Fintech — Earned Wage Access / Payroll Financing', country='Pakistan (Karachi)',
         website='https://novafinance.pk', contactChannel='Website "Book a Demo" form (email not published; verify before send)',
         decisionMaker='Not publicly named on site',
         productOfInterest='PB-SVC-CRM-SALES (Sales + Leads CRM, $4,050 intl list)',
         score=59, notes='ICP: CRM & Operations (fintech ops). Sources: novafinance.pk (EWA product; SECP NBFC licence SECP/LRD/165/VFPL/2024; entity Viva Finance (Private) Limited, incorporated 2024-07-24; employer demo form); facebook.com Pakistan Fintech Network membership post (Feb 2025); LinkedIn post by Fintech News Pakistan on Salary On Time payroll-financing launch. Hook: employer B2B acquisition pipeline behind the demo form. Score: Need 16 (demo-form B2B acquisition; sales-pipeline need inferred, not publicly demonstrated) + Authority 13 (no named principal on site) + Budget 18 (licensed NBFC; third-party funding reports) + Timing 12 (recent product-launch signal). Score 59 = Nurture band - no draft this cycle. Compliance: ' + COMP),
    dict(businessName='Apex Tuition Australia', industry='Education / Tutoring', country='Australia (national, online + in person)',
         website='https://www.apextuitionaustralia.com', contactChannel='Website contact (verify before send)',
         decisionMaker='Not publicly named on site',
         productOfInterest='PB-SVC-EDU-LMS (Learning Management System, $3,600 intl list)',
         score=54, notes='ICP: Education. Source: apextuitionaustralia.com/our-tutors/high-school-tutors (search 2026-12-03): Years 7-12 private tutoring across VCE, HSC, QCE, SACE, WACE and IB, online or in person. Hook: multi-state cohort scheduling + tutor allocation + progress tracking. Score: Need 20 (multi-curricula tutor-matching operations) + Authority 12 + Budget 12 + Timing 10. Compliance: ' + COMP),
    dict(businessName='PrimeArz', industry='Real Estate Marketplace', country='Pakistan',
         website='https://primearz.com', contactChannel='Website contact (verify before send)',
         decisionMaker='Not publicly named on site',
         productOfInterest='PB-SVC-RE-PORTAL (Property Listing Portal + Admin, $3,750 intl list)',
         score=54, notes='ICP: Real Estate (portals). Source: primearz.com (search 2026-12-03): homes search, verified agents and agencies, developer projects hub in one marketplace. Hook: agent submission dashboards + per-agent lead tracking. Score: Need 20 (agent/agency marketplace ops) + Authority 12 + Budget 12 + Timing 10. Compliance: ' + COMP),
    dict(businessName='Response Recruitment', industry='Recruitment / Temp Staffing', country='UK (London)',
         website='https://responserecruitment.co.uk', contactChannel='020 8965 1575 + website contact form (published on site; search result 2026-12-03)',
         decisionMaker='Not publicly named on site',
         productOfInterest='PB-SVC-LEAD-DASH (Lead Management Dashboard, $1,550 intl list)',
         score=53, notes='ICP: Lead Generation (recruiting firms). Source: responserecruitment.co.uk (search 2026-12-03): temp & contract staffing for North/West London and Middlesex, phone-first enquiries. Hook: candidate/client pipeline visibility + placement tracking. Score: Need 18 (high-volume temp placement; form/phone-based intake) + Authority 13 + Budget 14 + Timing 8. Compliance: ' + COMP),
    dict(businessName='Place Estate Agents (Place)', industry='Real Estate Agency', country='Australia (Brisbane, South East Queensland)',
         website='https://www.eplace.com.au', contactChannel='Website contact (verify before send)',
         decisionMaker='Not publicly named on site',
         productOfInterest='PB-SVC-RE-PORTAL (Property Listing Portal + Admin, $3,750 intl list)',
         score=52, notes='ICP: Real Estate (brokerages). Source: eplace.com.au (search 2026-12-03): residential sales and rentals agency specialising in Brisbane real estate. Hook: listing + enquiry pipeline per agent across offices. Score: Need 18 + Authority 12 + Budget 14 + Timing 8. Compliance: ' + COMP),
    dict(businessName='Love Success', industry='Recruitment (PA/Admin/Office Support)', country='UK (London)',
         website='https://lovesuccess.co.uk', contactChannel='020 7870 7177 + website contact (published on site; search result 2026-12-03)',
         decisionMaker='Not publicly named on site',
         productOfInterest='PB-SVC-LEAD-DASH (Lead Management Dashboard, $1,550 intl list)',
         score=50, notes='ICP: Lead Generation (recruiting firms). Source: lovesuccess.co.uk (search 2026-12-03): permanent and temp PA/admin/office-support recruitment, London. Hook: client/candidate pipeline dashboard. Score: Need 16 + Authority 14 + Budget 12 + Timing 8. Compliance: ' + COMP),
    dict(businessName='Blue Ocean Corporation', industry='Corporate Training', country='UAE (Abu Dhabi/Dubai) + regional',
         website='https://www.blueoceanacademy.com', contactChannel='Website contact (phones published on site pages; verify before send)',
         decisionMaker='Not publicly identified on public pages reviewed',
         productOfInterest='PB-SVC-EDU-LMS (Learning Management System, $3,600 intl list)',
         score=50, notes='ICP: Education/corporate L&D. Source: blueoceanacademy.com leadership-training pages (search 2026-12-03): corporate leadership/management programs, Abu Dhabi office phone published. Hook: learner portal + certificates at scale. Score: Need 14 (large training org; systems need not publicly visible) + Authority 10 (buyer hard to identify publicly) + Budget 18 + Timing 8. Compliance: ' + COMP),
    dict(businessName='Rubix Learning', industry='Education / Online Tutoring', country='Australia (Melbourne)',
         website='https://rubixlearning.com.au', contactChannel='Website contact (verify before send)',
         decisionMaker='Not publicly named on site',
         productOfInterest='PB-SVC-EDU-WEB (Online Course Website, $1,400 intl list)',
         score=48, notes='ICP: Education. Source: rubixlearning.com.au/high-school-tutoring-melbourne (search 2026-12-03): one-on-one online tutoring, Years 7-12, every VCE subject. Hook: enrolment + session-booking flow. Score: Need 16 + Authority 12 + Budget 10 + Timing 10. Compliance: ' + COMP),
]

with open(P, encoding='utf-8-sig') as f:
    rdr = csv.DictReader(f)
    fields = rdr.fieldnames
    existing = list(rdr)

lid = fields[0]  # carries BOM in raw file if present
have = {r[lid] for r in existing}
n = 0
for i, d in enumerate(rows_new):
    d['leadId'] = f'PB-L-{85 + i:04d}'
    assert d['leadId'] not in have, f'duplicate {d["leadId"]}'
    row = {k: '' for k in fields}
    row.update({k: str(v) for k, v in d.items() if k in row or True})
    row['status'] = 'Researched'
    row['lastContacted'] = ''
    row['nextFollowUp'] = DUE
    existing.append(row)
    n += 1

with open(P, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(existing)

print(f'APPENDED {n} leads -> PB-L-0085..PB-L-0097; CRM total now {len(existing)}')
# sanity re-read
with open(P, encoding='utf-8-sig') as f:
    rr = list(csv.DictReader(f))
stages = {}
for r in rr:
    stages[r['status']] = stages.get(r['status'], 0) + 1
print('stages:', stages)
print('last id:', rr[-1][lid], '|', rr[-1]['businessName'], '| score', rr[-1]['score'])
