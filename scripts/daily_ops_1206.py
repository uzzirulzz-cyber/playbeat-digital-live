#!/usr/bin/env python3
"""Daily ops cycle 2026-12-06 (cron 544946) — append 15 researched leads
(PB-L-0098..PB-L-0112) to the PlayBeat sales CRM as stage Researched.

Rules honored:
- Public business info only; source URL + verification date in every note.
- Scorecard (Need 0-30 / Authority 0-25 / Budget 0-25 / Timing 0-20) recorded.
- expectedValueUsd = catalog intl list price of productOfInterest (no floors).
- No contact made: lastContacted empty, status Researched, nextFollowUp = today.
- No fabricated names: decisionMaker 'Not publicly named' unless published.
"""
import csv
import shutil

CSV = "/home/z/my-project/download/playbeat-sales-crm.csv"
TODAY = "2026-12-06"

NEW = [
 ("PB-L-0098","IIPD Global (Institute of Innovation and Professional Development)","Corporate Training / Professional Development","UAE + Saudi Arabia (Dubai, Abu Dhabi, Riyadh)","iipdglobal.com","training@iipdglobal.com (on-site verified 2026-12-06) + +971 4 345 6732 (Dubai) + +966 59 835 6635 (Riyadh)","Not publicly named (info@ + phone lines only)","PB-SVC-EDU-LMS",74,"2026-12-06",3600.0,
  "Competency-driven corporate training across 15+ domains; 600+ courses, 500+ corporate clients, 15,000+ professionals trained, offices in Dubai (Al Qusais Plaza), Abu Dhabi and Riyadh; ACTVET/KHDA/TVTC approved. Source: https://iipdglobal.com/organizations (fetched 2026-12-06). Scorecard: Need 26 (600+ programmes + 3-country delivery = demonstrable multi-instructor LMS need) / Authority 16 (training@ verified on-site; no DM named) / Budget 22 (3-country accredited footprint = active tech spend) / Timing 10 (scale signals growing). Draft prepared 2026-12-06: 2026-12-06_PB-L-0098_IIPD-Global_first-touch.md (READY, on-site-verified email; send needs owner go)."),
 ("PB-L-0099","Back Office Middle East (Back Office)","BPO / Call Center Outsourcing","UAE (Dubai Outsource Zone)","backofficeme.com","enquiry@backofficeme.com (on-site verified 2026-12-06) + +971 4 327 666","Not publicly named (enquiry@ + phone only)","PB-SVC-CRM-OMNI",72,"2026-12-06",8450.0,
  "Call center services, answering services, appointment booking, inbound help desk, lead generation and telesales run from Building 4, Dubai Outsource Zone; claims 500+ client organizations. Source: https://www.backofficeme.com/contact-us (fetched 2026-12-06). Scorecard: Need 26 (core service = omnichannel inquiry handling for hundreds of client orgs = direct CRM-OMNI fit) / Authority 18 (enquiry@ verified on-site, B2B contact) / Budget 20 (500+ orgs served, DOZ premises, multi-line operations) / Timing 8 (no public trigger). Draft prepared 2026-12-06: 2026-12-06_PB-L-0099_Back-Office-ME_first-touch.md (READY, on-site-verified email; send needs owner go)."),
 ("PB-L-0100","Fiza Logistics (Pvt) Ltd","Freight Forwarding & Logistics","Pakistan (Karachi HQ, Peshawar, Torkham, Gwadar) + Afghanistan (Kabul)","fizalogistics.com","info@fizalogistics.com (on-site verified 2026-12-06) + +92-21-32464132","Not publicly named (info@ + phones only)","PB-SVC-CRM-SALES",64,"2026-12-06",4050.0,
  "Ocean/air/rail freight, customs brokerage, project cargo, Afghanistan transit; operating since 1968; 5 offices + 4 specialized Karachi warehouses; 24/7 operations. Source: https://www.fizalogistics.com/contact (fetched 2026-12-06). Scorecard: Need 24 (multi-branch shipment/customs coordination runs on phone/email; 5-office network = pipeline fragmentation risk) / Authority 18 (info@ verified on-site) / Budget 14 (established asset-backed operator) / Timing 8. Draft prepared 2026-12-06: 2026-12-06_PB-L-0100_Fiza-Logistics_first-touch.md (READY, on-site-verified email; send needs owner go)."),
 ("PB-L-0101","Outsource Dubai, Manpower Solutions LLC","BPO / Staff Outsourcing / RPO","UAE (Dubai + Sharjah)","outsourcedubai.com","info@outsourcedubai.com (on-site verified 2026-12-06; jobs@ excluded - jobseekers only) + hotline +971 56 806 0436","Not publicly named (info@ + phones only)","PB-SVC-CRM-SALES",64,"2026-12-06",4050.0,
  "Outsourced functions incl. Sales outsourcing, RPO/talent acquisition, payroll/EOR and offshore dev; operating since 2010 from 3 UAE offices (Millennium Executive Tower, Conrad Tower, Sharjah Publishing City). Source: https://outsourcedubai.com/contact-us (fetched 2026-12-06). Scorecard: Need 22 (client sales/RPO teams need pipeline + reporting visibility) / Authority 16 (info@ verified on-site) / Budget 18 (3 offices, 12+ years, multi-service lines) / Timing 8. No draft (rank 4 on verified-need tie-break vs PB-L-0100)."),
 ("PB-L-0102","TASC Outsourcing","Staffing & Outsourcing","UAE + Saudi Arabia","tascoutsourcing.com","info@tascoutsourcing.com (published per site contact page search snippet 2026-12-06; re-verify on-site before send) + +971 50 121 5241 (UAE) + +966 55 397 0703 (KSA)","Not publicly named","PB-SVC-CRM-SALES",61,"2026-12-06",4050.0,
  "Manpower/staff outsourcing and recruitment across UAE and KSA with published emails and dual-country phone lines. Source: https://www.tascoutsourcing.com/en-ae/contact (search snippet 2026-12-06). Scorecard: Need 20 (high-volume candidate/client pipeline) / Authority 15 (info@ published) / Budget 18 (dual-country ops) / Timing 8. Email NOT yet on-site verified - verify before any send."),
 ("PB-L-0103","EduDelphi","Training & Exam-Prep Courses","UAE (Dubai)","edudelphi.com","info@edudelphi.com (published; search snippet 2026-12-06; re-verify on-site) + +971 4 396 3634","Not publicly named","PB-SVC-EDU-LMS",61,"2026-12-06",3600.0,
  "Courses & training provider in Dubai with enquiry form, phone and WhatsApp channel. Source: https://edudelphi.com/ae/contact-us (search snippet 2026-12-06). Scorecard: Need 22 (course sales via WhatsApp/email = manual coordination) / Authority 15 (info@ published) / Budget 16 / Timing 8. Email not yet on-site verified."),
 ("PB-L-0104","Chicago Management Training Institute (CMTI)","Corporate Training","UAE (Dubai)","chicagomti.com","Info@chicagomti.com (published; search snippet 2026-12-06; re-verify on-site) + +971 4 354 7997","Not publicly named","PB-SVC-EDU-LMS",61,"2026-12-06",3600.0,
  "Corporate training institute in Dubai with certificate programs, corporate training and verification services. Source: https://chicagomti.com/contact-us (search snippet 2026-12-06). Scorecard: Need 22 (delegate coordination + certificate verification flow) / Authority 15 (Info@ published) / Budget 16 / Timing 8. Email not yet on-site verified."),
 ("PB-L-0105","London Academy of Trading (LAT)","Trading Education / FinTech-adjacent","UK (London)","lat.london","info@lat.london (on-site verified 2026-12-06) + +44 (0)20 3435 4629","Not publicly named (info@ + phone only)","PB-SVC-EDU-LMS",60,"2026-12-06",3600.0,
  "Trading academy at 2nd Floor, University of Law Bloomsbury Campus, 11-13 Ridgmount Street, London WC1E 7AQ; 11 structured courses incl. Advanced Trading and Summer Trading School; UKRLP provider 10037116 registered ACTIVE (https://ukrlp.education.gov.uk/search/provider/10037116). Source: https://www.lat.london/contact-us (fetched 2026-12-06). Scorecard: Need 22 (multi-course cohort/assessment ops) / Authority 14 (info@ verified on-site; no DM named) / Budget 16 (central-London campus, accredited) / Timing 8. Email NOT yet on-site verified."),
 ("PB-L-0106","The Enrichment Classroom","Tuition & Enrichment (student care + childcare)","Singapore (4 centres: Jurong West x2, Bukit Batok, Sembawang)","enrichment.com.sg","canberra@enrichment.com.sg (domain email; on-site verified 2026-12-06); per-centre gmail inboxes enrichmentpioneer@gmail.com etc.; centre phones 6795 0758 / 6561 8292 / 6792 9157 / 8102 6003","Not publicly named (owner-operated centres)","PB-SVC-EDU-WEB",60,"2026-12-06",1400.0,
  "4 enrichment classrooms + 1 student care centre + 1 childcare centre across Singapore community clubs; per-centre gmail inboxes = scattered enrolment handling. Source: https://www.enrichment.com.sg/contact.html (fetched 2026-12-06). Scorecard: Need 22 (multi-centre enquiries via separate gmails/phones) / Authority 16 (direct centre contacts verified on-site) / Budget 12 (community-club lean ops) / Timing 10 (2026 enrolment ongoing)."),
 ("PB-L-0107","Oasis Education","Education Consultancy + Registered Migration Agent","Australia (Darwin, Sydney)","oasiseducation.com.au","Website contact form (email not published; verify before send)","Not publicly named","PB-SVC-CRM-SALES",60,"2026-12-06",4050.0,
  "Registered migration agent & education consultant for international students: university admissions, visas, immigration pathways. Source: https://www.oasiseducation.com.au (search snippet 2026-12-06). Scorecard: Need 22 (agent/enquiry pipeline for intakes + visa deadlines) / Authority 14 (form only) / Budget 12 / Timing 12 (intake cycles). Email NOT published - verify before any send."),
 ("PB-L-0108","ACB Logistics","Freight Forwarding & Logistics","Pakistan (Karachi)","acb.com.pk","info@acb.com.pk + info@acb-logistic.com (published; search snippet 2026-12-06; re-verify on-site)","Not publicly named","PB-SVC-CRM-SALES",60,"2026-12-06",4050.0,
  "Freight forwarding and logistics services, Mon-Fri office hours published. Source: https://www.acb.com.pk/contact.php (search snippet 2026-12-06). Scorecard: Need 22 (shipment inquiry handling across email pair) / Authority 16 (two published emails) / Budget 14 / Timing 8. Email not yet on-site verified."),
 ("PB-L-0109","London PPC Agency","Digital Marketing (PPC)","UK (London)","londonppcagency.co.uk","info@londonppcagency.co.uk (published; search snippet 2026-12-06; re-verify on-site)","Not publicly named","PB-SVC-LEAD-DASH",60,"2026-12-06",1550.0,
  "PPC agency selling lead-gen services; own enquiries via email/form. Source: https://www.londonppcagency.co.uk/contact (search snippet 2026-12-06). Scorecard: Need 22 (agency leads tracked ad-hoc; LEAD-DASH dedupe/status hub fit) / Authority 14 (info@ published) / Budget 16 (paid-ads shop = tooling spend) / Timing 8. Email not yet on-site verified."),
 ("PB-L-0110","Maple Forest","PPC / Digital Marketing Agency","UK (London)","mapleforest.co.uk","growmybusiness@mapleforest.co.uk (published; search snippet 2026-12-06; re-verify on-site) + +44 20 7993 8886","Not publicly named","PB-SVC-LEAD-DASH",58,"2026-12-06",1550.0,
  "PPC agency for SMBs at China Works, 100 Black Prince Road, London SE1 7SJ. Source: https://www.mapleforest.co.uk/contact-us (search snippet 2026-12-06). Scorecard: Need 22 / Authority 14 (published email + phone) / Budget 14 / Timing 8. Email not yet on-site verified."),
 ("PB-L-0111","Cargo Link (Pakistan)","Freight Forwarding","Pakistan (Karachi)","cargolink.com.pk","info@cargolink.com.pk (published via industry listing 2026-12-06; re-verify on-site before send) + (92-21) 111 734 266","Not publicly named","PB-SVC-CRM-DASH",58,"2026-12-06",1700.0,
  "Karachi freight forwarder listed with email + UAN phone. Source: https://plastipackpakistan.com/freight-forwarder (industry listing, search snippet 2026-12-06; company site cargolink.com.pk). Scorecard: Need 22 / Authority 14 / Budget 14 / Timing 8. Email not yet on-site verified."),
 ("PB-L-0112","Tundra Technical Solutions","Tech Staffing / Recruitment","Canada (Toronto, Ontario)","tundratechnical.ca","Website contact (verify before send)","Not publicly named","PB-SVC-CRM-SALES",58,"2026-12-06",4050.0,
  "Global staffing firm: direct source curation + recruitment, Toronto HQ. Source: https://www.tundratechnical.ca (search snippet 2026-12-06). Scorecard: Need 20 (candidate pipeline volume) / Authority 12 (no published email captured) / Budget 18 (active hiring = spend) / Timing 8. Email NOT published - verify before any send."),
]

rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
existing_ids = {r["leadId"] for r in rows}
for tup in NEW:
    lid = tup[0]
    assert lid not in existing_ids, f"duplicate {lid}"
assert len(rows) == 97, f"expected 97 rows, got {len(rows)}"

fields = ["leadId","businessName","industry","country","website","contactChannel","decisionMaker","productOfInterest","score","status","lastContacted","nextFollowUp","expectedValueUsd","notes"]
for lid, name, ind, country, site, chan, dm, sku, score, due, ev, notes in NEW:
    rows.append({
        "leadId": lid, "businessName": name, "industry": ind, "country": country,
        "website": site, "contactChannel": chan, "decisionMaker": dm,
        "productOfInterest": sku, "score": str(score), "status": "Researched",
        "lastContacted": "", "nextFollowUp": TODAY,
        "expectedValueUsd": f"{ev:.2f}", "notes": notes,
    })

bak = CSV + ".bak-20261206"
shutil.copy(CSV, bak)
with open(CSV, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)

check = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
print("rows now:", len(check))
new_ids = [r["leadId"] for r in check if r["leadId"].startswith("PB-L-01") or r["leadId"] in {t[0] for t in NEW}]
print("appended:", len(new_ids), new_ids[:3], "...", new_ids[-3:])
print("stage dist:", {s: sum(1 for r in check if r['status']==s) for s in ('Researched','Contacted','Qualified')})
print("backup:", bak)
EOF = None
