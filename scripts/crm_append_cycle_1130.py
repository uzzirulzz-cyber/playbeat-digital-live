#!/usr/bin/env python3
"""Daily cycle 2026-11-29 (evening): append 14 NEW researched leads to the CRM.
Every fact sourced from live web research this cycle (search result pages /
on-site fetches); scores use the catalog scorecard (Need 0-30 / Authority 0-25 /
Budget 0-25 / Timing 0-20). No stage is advanced beyond Researched; nothing is
sent; no contact data is claimed as verified unless it was actually seen."""
import csv

CRM = "/home/z/my-project/download/playbeat-sales-crm.csv"

NEW = [
    # leadId, businessName, industry, country, website, contactChannel, productOfInterest,
    # score, nextFollowUp, expectedValueUsd, notes
    ("PB-L-0058", "Metropolitan Premium Properties", "Real Estate", "UAE",
     "metropolitan.realestate", "Website contact form (Cloudflare-gated; email not verified - verify before send)",
     "PB-SVC-RE-MAPS", "72", "2026-11-30", "7900",
     "Dubai brokerage self-publishing scale stats: 18+ years experience, 7,000+ listings, 120+ industry awards, "
     "500+ agents across all offices - high-volume multi-agent market where per-agent lead tracking and map search "
     "(RE-MAPS) map directly onto their operation. Scorecard N28/A12/B20/T12=72. Source: metropolitan.realestate "
     "(search snippet, 2026-11-29); contact page Cloudflare-gated to agent fetch - email unverified."),
    ("PB-L-0059", "Summer Boarding Courses (SBC)", "Education", "UK",
     "summerboardingcourses.com", "info@summerboardingcourses.co.uk (published on contact page; verified on-site 2026-11-29)",
     "PB-SVC-EDU-WEB", "72", "2026-11-30", "1400",
     "Self-described UK multi-campus summer school operating 9 campuses incl. Eton College, Dulwich College London, "
     "Earlscliffe, Dukes Cambridge, Oxford College, Headington (verified on contact page 2026-11-29); 2027 season "
     "live with booking flow - seasonal enrolment window is an active trigger; enquiry/enrolment handling across 9 "
     "campuses fits EDU-WEB with EDU-LMS upgrade path. Phone +44 (0)1943 878518 published. Scorecard N26/A12/B18/T16=72. "
     "Source: summerboardingcourses.com/contact-us (fetched 2026-11-29)."),
    ("PB-L-0060", "Keller Williams Saudi Arabia", "Real Estate (Franchise)", "Saudi Arabia",
     "kwsaudiarabia.com", "Website contact form (email not published; verify before send)",
     "PB-SVC-CRM-SALES", "68", "2026-11-30", "4050",
     "KW franchise for Riyadh & Jeddah with named market centers (Jeddah MC, Jasmine MC) and REGA License "
     "#1200018764 verified on homepage 2026-11-29; franchise desk model with many agents per market center fits "
     "per-agent lead capture/routing (CRM-SALES). Scorecard N24/A14/B18/T12=68. Source: kwsaudiarabia.com (fetched "
     "2026-11-29); contact page returned timeout - email unverified."),
    ("PB-L-0061", "AIM Auditing", "Professional Services (Accounting & Audit)", "UAE",
     "aimauditing.net", "Website contact form (email not verified - verify before send)",
     "PB-SVC-BW-PORTAL", "66", "2026-12-01", "6400",
     "UAE audit/accounting/VAT/corporate-tax firm since 2002; approved auditor for ADGM, DAFZA and DMCC - "
     "multi-jurisdiction client base with recurring document exchange fits a gated client portal (BW-PORTAL: "
     "document vault, request tickets, audit trail). Scorecard N26/A12/B16/T12=66. Source: aimauditing.net "
     "(search snippet, 2026-11-29)."),
    ("PB-L-0062", "Velocity MENA", "Lead Generation / B2B Sales Outsourcing", "UAE",
     "velocitymena.ae", "Website contact form (email not verified - verify before send)",
     "PB-SVC-LEAD-AUTO", "65", "2026-12-01", "3900",
     "Outsourced B2B sales for tech vendors in UAE/GCC: trained inside-sales specialists, lead generation and full "
     "sales-cycle support - their own delivery depends on verified contact data and pipeline tracking (LEAD-AUTO: "
     "discovery+enrichment jobs, MX/SMTP verification). Scorecard N24/A13/B16/T12=65. Source: velocitymena.ae "
     "(search snippet, 2026-11-29)."),
    ("PB-L-0063", "St Giles International", "Education", "UK",
     "stgiles-international.com", "Website contact form (email not verified - verify before send)",
     "PB-SVC-EDU-WEB", "62", "2026-12-01", "1400",
     "English language teaching group, British Council accredited in the UK, with centres in England, Canada, USA, "
     "New Zealand, Australia and language centres in France/Switzerland - multi-centre course sales and student "
     "communication fits EDU-WEB (upgrade path EDU-LMS). Scorecard N24/A12/B16/T10=62. Source: stgiles-international.com "
     "and lsi.edu search snippets (2026-11-29)."),
    ("PB-L-0064", "Business Setup Worldwide Services (BSW)", "Professional Services (Company Formation)", "UAE",
     "businesssetup.com", "Website contact form (email not verified - verify before send)",
     "PB-SVC-CRM-SALES", "62", "2026-12-01", "4050",
     "Dubai-based consulting firm offering business setup, banking, tax and corporate services worldwide, "
     "serving 50+ countries - high inquiry volume across jurisdictions needs inquiry capture, routing and "
     "consultant assignment (CRM-SALES). Scorecard N24/A12/B16/T10=62. Source: businesssetup.com (search snippet, "
     "2026-11-29)."),
    ("PB-L-0065", "samedaydoctor", "Healthcare (Private GP Clinic)", "UK",
     "samedaydoctor.org", "Website contact form (email not verified - verify before send)",
     "PB-SVC-CRM-SALES", "60", "2026-12-01", "4050",
     "Central London private GP practice: fast same-day and video appointments with blood tests and full medical "
     "services on site - appointment demand arrives across phone/web/video and needs routing + response SLAs "
     "(CRM-SALES: multi-channel lead ingestion, round-robin routing). Scorecard N22/A12/B16/T10=60. Source: "
     "samedaydoctor.org (search snippet, 2026-11-29)."),
    ("PB-L-0066", "The London General Practice", "Healthcare (Private GP Clinic)", "UK",
     "thelondongeneralpractice.com", "Website contact form (email not verified - verify before send)",
     "PB-SVC-CRM-SALES", "60", "2026-12-02", "4050",
     "Private Harley Street GP providing medical services 24hrs a day, 7 days a week, same-day appointments - "
     "always-on intake across channels with screening upsell fits CRM-SALES routing/SLA. Scorecard N22/A12/B16/T10=60. "
     "Source: thelondongeneralpractice.com (search snippet, 2026-11-29)."),
    ("PB-L-0067", "D&B Properties", "Real Estate", "UAE",
     "dandbdubai.com", "Website contact form (email not verified - verify before send)",
     "PB-SVC-RE-PORTAL", "60", "2026-12-02", "3750",
     "Dubai real estate agency positioning as leading agency offering a wide range of properties for sale and rent - "
     "multi-category inventory with search/filter discovery fits RE-PORTAL. Scorecard N22/A12/B16/T10=60. Source: "
     "dandbdubai.com (search snippet, 2026-11-29)."),
    ("PB-L-0068", "Sultan Middle East Real Estate", "Real Estate", "Saudi Arabia",
     "realestate.sultanmiddleeast.com", "Website contact form (email not verified - verify before send)",
     "PB-SVC-RE-PORTAL", "58", "2026-12-02", "3750",
     "Saudi Arabia-based real estate and investment services company connecting property owners, developers, buyers "
     "and investors - multi-sided property discovery fits RE-PORTAL with agent/developer submission flows. Scorecard "
     "N22/A12/B14/T10=58. Source: realestate.sultanmiddleeast.com (search snippet, 2026-11-29)."),
    ("PB-L-0069", "ConnectLead", "Lead Generation", "UAE",
     "connectleadagency.com", "Website contact form (email not verified - verify before send)",
     "PB-SVC-LEAD-DASH", "58", "2026-12-02", "1550",
     "B2B lead generation agency for UAE/Dubai/Gulf: cold email, LinkedIn, SDR appointment setting, paid ads, "
     "qualified meetings in 14 days - campaign-heavy pipeline tracking fits LEAD-DASH stages. Scorecard "
     "N20/A12/B14/T12=58. Source: connectleadagency.com (search snippet, 2026-11-29)."),
    ("PB-L-0070", "Freightworks", "Logistics / Freight Forwarding", "UAE",
     "freightworks.com", "+971 4 204 4444 (phone published; email not verified - verify before send)",
     "PB-SVC-CRM-DASH", "56", "2026-12-02", "1700",
     "International freight forwarder and logistics provider in Dubai - shipment/customer coordination currently "
     "spread across channels fits a CRM command center (CRM-DASH: contact directory, Kanban pipeline, follow-ups). "
     "Scorecard N20/A12/B14/T10=56. Source: freightworks.com (search snippet, 2026-11-29)."),
    ("PB-L-0071", "Leadee", "Lead Generation", "UAE",
     "leadee.co", "Website contact form (email not verified - verify before send)",
     "PB-SVC-LEAD-DASH", "54", "2026-12-02", "1550",
     "Dubai growth agency running outbound, ABM and lead data for B2B buyers alongside AI search, SEO, content, "
     "social and paid ads - lead-data operations fit LEAD-DASH organization/dedup. Scorecard N20/A12/B14/T10=54. "
     "Source: leadee.co (search snippet, 2026-11-29)."),
]

with open(CRM, newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    fields = reader.fieldnames
    rows = list(reader)

existing_ids = {r["leadId"] for r in rows}
for lid, *_ in NEW:
    assert lid not in existing_ids, f"duplicate {lid}"

template = {k: "" for k in fields}
added = 0
for lid, biz, ind, ctry, web, chan, sku, score, due, ev, notes in NEW:
    r = dict(template)
    r.update({"leadId": lid, "businessName": biz, "industry": ind, "country": ctry,
              "website": web, "contactChannel": chan, "decisionMaker": "Not publicly named",
              "productOfInterest": sku, "score": score, "status": "Researched",
              "lastContacted": "", "nextFollowUp": due, "expectedValueUsd": ev,
              "notes": notes})
    rows.append(r)
    added += 1

with open(CRM, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader(); w.writerows(rows)

from collections import Counter
print(f"appended {added} leads -> total {len(rows)}")
print("status counts:", dict(Counter(r['status'] for r in rows)))
print(f"EV of new leads: {sum(int(x[9]) for x in NEW)} USD (catalog list prices)")
