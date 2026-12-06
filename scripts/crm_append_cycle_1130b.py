#!/usr/bin/env python3
"""Daily cycle 2026-11-30 (executed 2026-12-01 00:00 +08): append 13 NEW researched
leads (PB-L-0072 -> PB-L-0084) to the CRM.
Every fact sourced from live web research this cycle (search result pages /
on-site fetches, source + fetch date in Notes); scores use the catalog scorecard
(Need 0-30 / Authority 0-25 / Budget 0-25 / Timing 0-20). Stage stays Researched
for all; nothing is sent; contact data is marked verified only where it was
actually seen published on the prospect's own site this cycle."""
import csv
from collections import Counter

CRM = "/home/z/my-project/download/playbeat-sales-crm.csv"

NEW = [
    ("PB-L-0072", "Matrix Education", "Education (Tutoring College)", "Australia",
     "matrix.edu.au", "info@matrix.edu.au (published on contact page; verified on-site 2026-12-01) + 1300 008 008",
     "Not publicly named", "PB-SVC-CRM-SALES", "71", "2026-12-01", "4050",
     "Structured Year 3-12 tutoring college: own site claims 50,000+ students; 8 campuses verified on contact page "
     "(Bella Vista, Chatswood, Epping, Hurstville, Parramatta, Strathfield, Sydney City, Box Hill VIC) fetched "
     "2026-12-01. Enrolment is a web form with a 'we'll contact you within 24 hours' promise - high-volume termly "
     "enrolment + parent comms across 8 campuses fits CRM-SALES (ingestion, routing, SLA timers); EDU-LMS upgrade "
     "path. Scorecard N26/A13/B20/T12=71. Source: matrix.edu.au/contact-us (fetched 2026-12-01)."),
    ("PB-L-0073", "PROTRAINING", "Education (Corporate Training)", "UAE",
     "protraining.net", "marketing@protraining.net (published on contact page; verified on-site 2026-12-01) + +971 4 346 8835",
     "Founder Patricia O'Sullivan (named on company site snippet; contact page names no individual)",
     "PB-SVC-EDU-LMS", "69", "2026-12-01", "3600",
     "KHDA-licensed corporate training provider in Dubai since 2003, founded by Patricia O'Sullivan (per company "
     "site text, search snippet 2026-12-01); bilingual EN/AR delivery in-person + online; catalog spans leadership, "
     "sales, AI training, simulations, team building; Office 306 IFZA Towers, Dubai Silicon Oasis (contact page "
     "fetched 2026-12-01; WhatsApp widget published). Multi-client corporate cohorts + bilingual content ops fit "
     "EDU-LMS (courses, cohorts, certificates). Scorecard N24/A17/B16/T12=69. Source: protraining.net/contact-us."),
    ("PB-L-0074", "FIRE Saudi", "Real Estate", "Saudi Arabia",
     "fire-saudi.com", "info@fire-saudi.com (published on site; verified on-site 2026-12-01) + +966 5000 22478",
     "Not publicly named", "PB-SVC-RE-PORTAL", "68", "2026-12-01", "3750",
     "Riyadh agency with head office in KAFD serving expats, foreign investors and companies - rent, buy, office and "
     "investment services under 'European standards' positioning (own site, fetched 2026-12-01). Market trigger: "
     "REGA news 'Non-Saudi Property Ownership System Enters into Force' (rega.gov.sa, search 2026-12-01) - "
     "foreign-investor enquiry volume should grow; investor-facing multilingual listing portal + enquiry routing "
     "fits RE-PORTAL. Scorecard N24/A16/B14/T14=68. Sources: fire-saudi.com; rega.gov.sa (search)."),
    ("PB-L-0075", "Martal Group", "Lead Generation / B2B Sales Outsourcing", "Canada",
     "martal.ca", "Website contact form (email not verified - verify before send)",
     "Not publicly named", "PB-SVC-LEAD-AUTO", "65", "2026-12-02", "3900",
     "B2B lead generation and sales agency with international delivery (own site: high-quality B2B leads generated "
     "and qualified by its sales team) - prospect-data operations are their product; LEAD-AUTO (discovery + "
     "enrichment + MX/SMTP verification) matches the delivery stack. Scorecard N26/A13/B16/T10=65. Source: "
     "martal.ca (search snippet, 2026-12-01)."),
    ("PB-L-0076", "Titanium Tutors", "Education (Tutoring Agency)", "UK",
     "titaniumtutors.co.uk", "Website contact form (email not verified - verify before send)",
     "Founded 2011 and run by a qualified teacher (own site; individual name not on public snippet)",
     "PB-SVC-CRM-SALES", "63", "2026-12-02", "4050",
     "London private tuition agency founded 2011: thousands of tutors, 200+ subjects, home and online (own site) - "
     "enquiry -> tutor-match -> session coordination is a routing/matching pipeline that fits CRM-SALES (pipeline, "
     "routing, SLA timers). Scorecard N26/A13/B16/T8=63. Source: titaniumtutors.co.uk (search snippet, 2026-12-01)."),
    ("PB-L-0077", "The Private GP", "Healthcare (Private GP Clinic)", "UK",
     "theprivategp.uk", "Website contact form (email not verified - verify before send)",
     "Named doctors on site: Dr Bruce Jobling & Dr Emma Leon", "PB-SVC-CRM-SALES", "63", "2026-12-02", "4050",
     "24/7 private GP service in Hale, Cheshire and Wilmslow; clinic appointments 8am-10pm 7 days a week (own "
     "site); named GPs (Dr Bruce Jobling, Dr Emma Leon) are principals identifiable publicly; always-on "
     "multi-channel appointment intake fits CRM-SALES routing/SLA. Scorecard N22/A17/B14/T10=63. Source: "
     "theprivategp.uk (search snippet, 2026-12-01)."),
    ("PB-L-0078", "Edu-Kingdom College", "Education (Tutoring)", "Australia",
     "edukingdomcollege.com", "Website contact / free-assessment booking (email not verified - verify before send)",
     "Not publicly named", "PB-SVC-CRM-SALES", "63", "2026-12-02", "4050",
     "Sydney K-12 tutoring college network for HSC, OC and Selective coaching with a free-assessment booking flow "
     "(own site) - multi-campus assessment -> enrolment pipeline fits CRM-SALES routing. Scorecard "
     "N24/A13/B16/T10=63. Source: edukingdomcollege.com (search snippet, 2026-12-01)."),
    ("PB-L-0079", "Cervera Real Estate", "Real Estate (Brokerage)", "US",
     "cervera.com", "Website contact form (email not verified - verify before send)",
     "Not publicly named", "PB-SVC-CRM-SALES", "62", "2026-12-02", "4050",
     "Miami brokerage with exclusive new developments across Miami, Miami Beach, Coconut Grove, Key Biscayne, "
     "Coral Gables and Hallandale (own site); large agent roster + developer project sales = agent lead routing "
     "and developer reporting pain (CRM-SALES; RE-PORTAL upgrade path). US geo maps to the CRM & Operations ICP "
     "line. Scorecard N24/A12/B18/T8=62. Source: cervera.com (search snippet, 2026-12-01)."),
    ("PB-L-0080", "Amaal Real Estate Brokerage", "Real Estate", "Saudi Arabia",
     "amaall.com", "Website inquiry form (email not verified - verify before send)",
     "Not publicly named", "PB-SVC-RE-PORTAL", "61", "2026-12-02", "3750",
     "Riyadh brokerage operating under REGA / Ministry of Housing / Ministry of Justice standards with structured "
     "brokerage, valuation and developer representation content (own site); inquiry-form intake without visible "
     "portal features fits RE-PORTAL listing + lead routing. Scorecard N22/A13/B14/T12=61. Source: amaall.com "
     "(search snippet, 2026-12-01)."),
    ("PB-L-0081", "Ignite Training", "Education (Corporate Training)", "UAE",
     "ignitetraining.com", "Website contact form (email not verified - verify before send)",
     "Not publicly named", "PB-SVC-EDU-LMS", "60", "2026-12-02", "3600",
     "Corporate training for Dubai and Abu Dhabi: leadership, communication, sales, corporate AI training and "
     "Celemi business simulations (own site); multi-programme client cohorts fit EDU-LMS delivery/certificate ops. "
     "Scorecard N22/A12/B14/T12=60. Source: ignitetraining.com (search snippet, 2026-12-01)."),
    ("PB-L-0082", "myGP Clinic", "Healthcare (Private GP)", "UK",
     "mygpclinic.co.uk", "Website contact / registration flow (email not verified - verify before send)",
     "Not publicly named", "PB-SVC-CRM-SALES", "60", "2026-12-02", "4050",
     "Private GP clinics in Manchester and Cheshire with membership registration, same-day appointments and a "
     "dedicated GP + concierge team (own site); member onboarding + appointment operations across clinics fit "
     "CRM-SALES. Scorecard N24/A12/B16/T8=60. Source: mygpclinic.co.uk (search snippet, 2026-12-01)."),
    ("PB-L-0083", "XCORE Freight", "Logistics / Freight Forwarding", "Pakistan",
     "xcorefreight.com", "Website contact form (email not verified - verify before send)",
     "Not publicly named", "PB-SVC-CRM-DASH", "56", "2026-12-02", "1700",
     "International freight forwarding and logistics company incorporated 2013, Karachi HQ, network across all "
     "major Pakistani cities (own site); shipment/quotation coordination across channels fits a CRM command "
     "center (CRM-DASH). PK is a priority geo for the CRM/RE ICP lines. Scorecard N22/A12/B14/T8=56 (Nurture "
     "band). Source: xcorefreight.com (search snippet, 2026-12-01)."),
    ("PB-L-0084", "Earthpk", "Real Estate (Property Portal)", "Pakistan",
     "earthpk.com", "Website contact (email not verified - verify before send)",
     "Not publicly named", "PB-SVC-RE-PORTAL", "52", "2026-12-02", "3750",
     "Pakistan property portal connecting agents in Karachi, Lahore and Islamabad with buyers (own site); "
     "listing submission + search flows without agent tooling fit RE-PORTAL; intl list price applies, PK "
     "storefront pricing if bought via storefront. Scorecard N20/A12/B12/T8=52 (Nurture band). Source: "
     "earthpk.com (search snippet, 2026-12-01)."),
]

with open(CRM, newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    fields = reader.fieldnames
    rows = list(reader)

existing_ids = {r["leadId"] for r in rows}
for lid, *_ in NEW:
    assert lid not in existing_ids, f"duplicate {lid}"
assert len(rows) == 71, f"expected 71 existing rows, got {len(rows)}"

template = {k: "" for k in fields}
added = 0
for lid, biz, ind, ctry, web, chan, dm, sku, score, due, ev, notes in NEW:
    r = dict(template)
    r.update({"leadId": lid, "businessName": biz, "industry": ind, "country": ctry,
              "website": web, "contactChannel": chan, "decisionMaker": dm,
              "productOfInterest": sku, "score": score, "status": "Researched",
              "lastContacted": "", "nextFollowUp": due, "expectedValueUsd": ev,
              "notes": notes})
    rows.append(r)
    added += 1

with open(CRM, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader(); w.writerows(rows)

print(f"appended {added} leads -> total {len(rows)}")
print("status counts:", dict(Counter(r["status"] for r in rows)))
print(f"EV of new leads: {sum(int(x[10]) for x in NEW)} USD (catalog intl list prices)")
ge60 = [r for r in rows if r["score"].isdigit() and int(r["score"]) >= 60]
print(f"score>=60 total: {len(ge60)}/{len(rows)}")
ev_all = sum(int(r["expectedValueUsd"]) for r in rows if r["expectedValueUsd"].isdigit())
print(f"EV all: {ev_all:,}")
