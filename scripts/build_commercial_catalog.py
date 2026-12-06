#!/usr/bin/env python3
# Playbeat Digital — Master Commercial Inventory & Pricing Catalog (Phase 1-3 deliverable)
import sys, os, csv
XLSX_SKILL_DIR = "/home/z/my-project/skills/xlsx"
for sub in [XLSX_SKILL_DIR, os.path.join(XLSX_SKILL_DIR, "templates")]:
    if sub not in sys.path:
        sys.path.insert(0, sub)
import base
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font, Alignment

OUT = "/home/z/my-project/download/PlayBeat-Commercial-Catalog.xlsx"
CSV_OUT = "/home/z/my-project/download/playbeat-sales-crm.csv"

# ═══════════════════════════ DATA ═══════════════════════════
RATE = 35  # blended senior South-Asia market rate, USD/h (ESTIMATE)
PLATFORM_HOURS = [
    ("B2C Digital Store — storefront SPA (catalog, cart, checkout, accounts)", "Storefront app", "React 19 + Vite + Tailwind, Cloudflare Pages/Worker assets", "Ready-to-sell (production)", 320),
    ("Cloudflare Worker commerce backend (catalog KV, orders, HMAC admin auth)", "deploy/worker.src.js", "TypeScript, Cloudflare Workers, KV", "Ready-to-sell (production)", 160),
    ("Payment rails — Rapid Gateway PKR + PayPal REST v2 + manual verification desk", "deploy/worker.src.js + OrdersView", "REST, webhook verification", "Ready-to-sell (production)", 80),
    ("Admin Control Room — 12-module operations console", "src/components/AdminPanelView.tsx", "React, Tailwind, admin bearer auth", "Ready-to-sell (production)", 260),
    ("Leads CRM (Izoko) — Kanban pipeline NEW → WON", "src/components/IzokoCrmView.tsx", "React + KV store", "Ready-to-sell (production)", 120),
    ("CRM Platform worker — multi-seat lead platform (users, leads, segments, campaigns)", "scripts/crm-d1-schema.sql + CrmPlatformView", "Cloudflare D1, TypeScript", "Sellable (white-label SaaS candidate)", 140),
    ("Meta channels suite — Messenger inbox+replies, IG profile/media, WhatsApp Cloud API send", "worker.src.js + Meta*View.tsx", "Graph API v23", "Ready-to-sell (token-gated)", 110),
    ("Google AdSense monetization + analytics (OAuth, /accounts reports)", "worker.src.js + AdSenseView.tsx", "AdSense Management API v2, OAuth2", "Ready-to-sell (production)", 70),
    ("TikTok for Business — Events API 2.0 lead events", "worker.src.js + TikTokView.tsx", "TikTok Business API v1.3", "Configured (pixel token pending)", 40),
    ("ElectronicFirst extraction & sync engine (crawl, classify, assemble, publish)", "scripts/ef-*.py/.js", "Python/Node pipeline, 6,523 SKUs", "Internal IP (reusable, high leverage)", 150),
    ("Google Shopping feed generator (PKR/USD XML)", "scripts/gen_google_feed.py", "Python, Merchant Center format", "Internal IP", 30),
    ("LIVE TV / IPTV storefront (16 channels, 3 plans, Xtream/ActiveCode)", "LiveTvSection.tsx + catalog", "React, HLS player config", "Ready-to-sell (production)", 60),
    ("AI Chat Box storefront section", "AiChatBoxSection.tsx", "React, LLM-ready widget", "Ready-to-sell (demo-grade)", 40),
    ("Brand & design system + service-visuals generator (35+ product images)", "scripts/gen-service-visuals.mjs", "Node canvas pipeline", "Internal IP", 50),
    ("DevOps pipeline (esbuild bundle, wrangler deploy, KV/D1, secrets management)", "deploy/", "Cloudflare toolchain", "Internal tool", 40),
]
PLATFORM_TOTAL_H = sum(h for *_, h in PLATFORM_HOURS)
PLATFORM_TOTAL_COST = PLATFORM_TOTAL_H * RATE

# Service categories: marginal per-delivery hours by tier, intl multipliers
CATS = {
    "Business Websites": (0, [1.00, 1.00, 1.10]),
    "E-Commerce": (0, [1.10, 1.15, 1.20]),
    "CRM & Operations": (0, [1.20, 1.30, 1.45]),
    "Lead Generation": (0, [1.10, 1.25, 1.40]),
    "Real Estate": (0, [1.05, 1.20, 1.35]),
    "Education": (0, [1.00, 1.15, 1.30]),
    "FinTech / Dashboards": (10, [1.10, 1.25, 1.50]),
    "Admin Systems": (0, [1.00, 1.15, 1.30]),
    "Automation": (0, [1.05, 1.20, 1.35]),
    "Custom Development": (15, [1.10, 1.30, 1.55]),
}
TIER_HOURS = {"Basic": 18, "Professional": 40, "Enterprise": 75}
def tier_money(cat):
    ex, mul = CATS[cat]
    cost = {t: (TIER_HOURS[t] + (ex if t == "Enterprise" else 0)) * RATE for t in TIER_HOURS}
    intl = {t: round(cost[t] / 0.45 * mul[i] / 50) * 50 for i, t in enumerate(["Basic", "Professional", "Enterprise"])}
    floor = {t: round(cost[t] * 1.35 / 25) * 25 for t in TIER_HOURS}
    return cost, intl, floor

# The 31 live storefront services (sku, name, cat, tier, pkr, usd_list, delivery, outcome, features[3], icp)
S = lambda *a: a
SERVICES = [
 ("PB-SVC-BW-CORP","Premium Corporate Business Website","Business Websites","Basic",149000,540,"10–14 Days",
  "A conversion-engineered authority website that turns executive brand trust into qualified inbound leads.",
  "8 custom-designed pages","Lead capture with WhatsApp & email routing","Technical SEO schema + Core Web Vitals",
  "SMBs and professional firms needing a credible online presence that generates inquiries"),
 ("PB-SVC-BW-CMS","Enterprise Company Website + Admin CMS","Business Websites","Professional",249000,900,"2–3 Weeks",
  "Corporate website plus a publishing dashboard so marketing teams ship pages, press releases and case studies without developers.",
  "12+ modular sections with CMS collections","Role-based admin publishing studio","Multi-language readiness + SEO automation",
  "Mid-size companies with internal marketing teams that publish content regularly"),
 ("PB-SVC-BW-PORTAL","Custom Multi-page Business Portal","Business Websites","Enterprise",299000,1080,"3–4 Weeks",
  "A gated digital workspace where clients and partners log in, download documents, open tickets and track requests.",
  "Authenticated client/partner workspaces","Document vault + support routing","Audit-trail moderation console",
  "Firms serving repeat clients (legal, consulting, logistics) that need a secure client hub"),
 ("PB-SVC-EC-STORE","Premium E-Commerce Store","E-Commerce","Basic",199000,720,"2–3 Weeks",
  "A fast, mobile-first online store engineered for checkout completion, with local and international payment rails built in.",
  "Category/search/quick-view storefront UX","Cart, discount codes, multi-rail checkout","Order dashboard + automated receipts",
  "Retailers and D2C brands launching or upgrading their online channel"),
 ("PB-SVC-EC-DIGI","Digital Products Marketplace","E-Commerce","Professional",275000,990,"3–4 Weeks",
  "A storefront purpose-built for selling digital keys and licenses with instant automated fulfillment after payment.",
  "Automated key vault + instant fulfillment","Supplier API sync + margin pricing engine","Multi-currency PKR/USD checkout",
  "Digital-goods resellers (game keys, software, gift cards) wanting automated delivery"),
 ("PB-SVC-EC-PLAT","Premium E-Commerce Platform (Products + Services + Admin CMS)","E-Commerce","Professional",299000,1080,"3–4 Weeks",
  "Unified commerce for mixed digital+physical catalogs and service packages, with one admin console for everything.",
  "Multi-category catalog architecture","Integrated checkout + order verification","Storefront CMS with live inventory",
  "Established sellers combining products, services and subscriptions in one platform"),
 ("PB-SVC-EC-MULTI","Multi-category Marketplace + Admin","E-Commerce","Enterprise",399000,1440,"4–6 Weeks",
  "A multi-vendor marketplace with vendor onboarding, commission tracking, settlements and moderation — the full operator stack.",
  "Vendor portals + payout ledgers","Split commission engine + invoicing","Executive analytics + dispute workflows",
  "Entrepreneurs and enterprises launching marketplace platforms in their niche"),
 ("PB-SVC-CRM-DASH","Business CRM Dashboard","CRM & Operations","Basic",225000,810,"2–3 Weeks",
  "One clean command center for every customer, deal stage, follow-up and staff activity — no more scattered spreadsheets.",
  "Contact/account directory + tags","Visual Kanban pipeline + stage metrics","Task assignments + reminders",
  "Growing teams (5–50 seats) replacing spreadsheets with their first real CRM"),
 ("PB-SVC-CRM-SALES","Sales + Leads CRM","CRM & Operations","Professional",299000,1080,"3–4 Weeks",
  "A high-velocity pipeline that captures leads from web forms, ads and WhatsApp, scores them and routes them to reps automatically.",
  "Webform/ad/WhatsApp lead ingestion","Round-robin routing + SLA timers","Quotation builder + forecasting",
  "Sales organizations (10+ reps) that live and die by response speed and pipeline discipline"),
 ("PB-SVC-CRM-OMNI","Omnichannel CRM — Email + WhatsApp + Leads","CRM & Operations","Enterprise",449000,1620,"4–6 Weeks",
  "Email, WhatsApp Business and web inquiries unified into one real-time team inbox with automated qualification and drips.",
  "Unified team inbox","Automated qualification + drip sequences","Agent analytics + SLA escalation",
  "Customer-facing teams handling high message volume across channels"),
 ("PB-SVC-CRM-ENT","Enterprise Operations & Communication CRM","CRM & Operations","Enterprise",599000,2160,"6–8 Weeks",
  "The full operational backbone: omnichannel CRM, billing, ticketing, branch operations and executive BI in one governed system.",
  "Multi-branch console + SLA ticketing","Automated WhatsApp/Email/SMS orchestration","Custom BI reports + ERP connectors",
  "Multi-branch enterprises needing one operational source of truth"),
 ("PB-SVC-LEAD-DASH","Lead Management Dashboard","Lead Generation","Basic",199000,720,"2 Weeks",
  "A clean hub to organize prospect lists, deduplicate, track outreach stages and export clean campaign segments.",
  "Multi-source import + dedup","Industry/city/score filtering","CSV/Excel exports + quotas",
  "Outbound sales teams that currently manage leads in spreadsheets"),
 ("PB-SVC-LEAD-AUTO","Automated Lead Intelligence Platform","Lead Generation","Professional",349000,1260,"3–5 Weeks",
  "Automated prospect discovery, contact enrichment and email/phone verification pushed straight into your CRM.",
  "Scheduled discovery + enrichment jobs","MX/SMTP email & phone validation","Campaign segmentation + CRM sync",
  "Growth teams doing consistent outbound who need verified contact data at scale"),
 ("PB-SVC-LEAD-PULSE","Enterprise Lead Pulse System","Lead Generation","Enterprise",549000,1980,"5–7 Weeks",
  "High-density lead discovery, multi-step verification, pipeline, campaigns and multi-seat governance in one platform (45,000+ records/cycle).",
  "Extraction jobs + worker orchestration","Multi-step verification pipelines","Multi-seat permissions + quotas",
  "Lead-gen agencies and enterprise sales orgs running volume outbound"),
 ("PB-SVC-RE-AGENCY","Real Estate Agency Website","Real Estate","Basic",199000,720,"2–3 Weeks",
  "A luxury property showcase with installment calculators and instant WhatsApp inquiry routing per listing.",
  "Project galleries + listing sliders","Installment calculator widget","Per-listing WhatsApp routing + CMS",
  "Real estate agencies and developers wanting listing-driven lead flow"),
 ("PB-SVC-RE-PORTAL","Property Listing Portal + Admin","Real Estate","Professional",349000,1260,"4–5 Weeks",
  "A searchable regional portal with multi-filter discovery, agent submission dashboards and lead tracking per agent.",
  "Multi-facet search + saved favorites","Agent registration + approval queue","Per-agent lead tracking + SEO landing pages",
  "Brokerage groups and property portals serving a full city or region"),
 ("PB-SVC-RE-MAPS","Premium Property Marketplace + Maps/Agents","Real Estate","Enterprise",499000,1790,"5–6 Weeks",
  "Interactive map search, verified agent directory, valuation workflows and scheduled site visits — a complete property marketplace.",
  "Interactive map search","Verified agent directory + valuations","Site-visit scheduling + agency console",
  "Property marketplaces and large brokerages in high-volume urban markets"),
 ("PB-SVC-EDU-WEB","Online Course Website","Education","Basic",199000,720,"2–3 Weeks",
  "A modern academy storefront that sells recorded courses, live cohorts and bootcamps with student portal access.",
  "Course catalog + syllabus previews","Enrollment checkout + student portal","Protected video lessons + admin panel",
  "Tutoring academies and independent educators monetizing courses online"),
 ("PB-SVC-EDU-LMS","Learning Management System (LMS)","Education","Professional",349000,1260,"4–5 Weeks",
  "A complete institutional LMS: multi-instructor courses, quizzes, grading, attendance and automated verifiable certificates.",
  "Modules, quizzes, assignments, gradebooks","Instructor/student/admin dashboards","Automated certificates with verification IDs",
  "Schools, academies and corporate training teams that need real course operations"),
 ("PB-SVC-EDU-AI","AI Language Learning Platform","Education","Enterprise",499000,1790,"5–6 Weeks",
  "Multilingual course platform with an AI conversation tutor, proctored assessments and verifiable digital certificates.",
  "Multilingual curriculum modules","AI tutor + automated proficiency grading","Proctored exams + verifiable certificates",
  "Language schools and edtech ventures differentiating with AI tutoring"),
 ("PB-SVC-FIN-DASH","Financial Analytics Dashboard","FinTech / Dashboards","Basic",249000,900,"3 Weeks",
  "Real-time executive visibility of revenue ledgers, cash-flow trends and settlement reconciliation with exportable statements.",
  "Multi-currency KPI telemetry","Automated ledger categorization","Role-scoped finance views + alerts",
  "Finance teams and CFOs drowning in manual spreadsheet reconciliation"),
 ("PB-SVC-FIN-ASSET","Digital Asset Market Dashboard","FinTech / Dashboards","Professional",349000,1260,"4–5 Weeks",
  "A live market tracking terminal with portfolio allocation, watchlists and price-alert engines for trading audiences.",
  "Live tickers + candlestick views","Watchlists + P&L calculators","Price-alert webhooks + feed health monitor",
  "Trading platforms, crypto communities and investment firms with retail users"),
 ("PB-SVC-FIN-PLAT","Custom FinTech Web Platform","FinTech / Dashboards","Enterprise",599000,2160,"6–8 Weeks",
  "Compliance-ready fintech application: KYC onboarding, double-entry wallet ledgers, multi-rail payments and audit logging.",
  "Double-entry ledger engine","KYC review workflow + RBAC approvals","Signed webhooks + secrets governance",
  "Fintech startups and financial service firms needing auditable money movement"),
 ("PB-SVC-ADM-DASH","Custom Admin Dashboard","Admin Systems","Basic",149000,540,"2 Weeks",
  "A bespoke internal console to run products, customers, orders and reports from one clean responsive interface.",
  "CRUD tables with search/filter/export","KPI cards + status widgets","Authenticated login + API integration",
  "Operations teams managing any business data currently locked in spreadsheets"),
 ("PB-SVC-ADM-RBAC","Enterprise Admin Panel + RBAC","Admin Systems","Professional",299000,1080,"3–4 Weeks",
  "Granular role-based administration with immutable audit trails and approval workflows for refunds, payouts and publishing.",
  "Role & permission matrix","Immutable audit logs","Approval workflows + API health diagnostics",
  "Companies with multiple staff roles that need governance and accountability"),
 ("PB-SVC-ADM-MULTI","Multi-role Management Platform","Admin Systems","Enterprise",449000,1620,"5–6 Weeks",
  "Multi-tenant operations platform for franchises, branches and partner portals with consolidated HQ reporting.",
  "Tenant-isolated branch/partner portals","Consolidated HQ analytics + quotas","SSO/OAuth2 + scheduled digests",
  "Franchises and multi-location businesses standardizing operations"),
 ("PB-SVC-AUTO-WF","Business Workflow Automation","Automation","Basic",199000,720,"10–14 Days",
  "Eliminate manual copy-paste work by connecting forms, spreadsheets, invoicing and WhatsApp notifications end to end.",
  "Up to 5 cross-app workflows","Webhook listeners + retry queues","Automated WhatsApp/Email status updates",
  "Any SMB with staff doing repetitive data-entry between systems"),
 ("PB-SVC-AUTO-CRM","CRM + Marketing Automation","Automation","Professional",349000,1260,"3–4 Weeks",
  "Automated lead nurturing, abandoned-cart recovery and segmented WhatsApp/email campaigns tied to CRM revenue attribution.",
  "Behavior-triggered journeys","Abandoned-cart recovery + upsells","Segmentation + UTM attribution",
  "E-commerce and service brands that lose revenue to manual follow-up"),
 ("PB-SVC-AUTO-ENT","Enterprise Automation Suite","Automation","Enterprise",499000,1790,"5–7 Weeks",
  "Background-worker architecture orchestrating inventory syncs, supplier dispatch, billing reconciliation and AI triage.",
  "Distributed job queues + retries","ERP/gateway/supplier orchestration","AI ticket classification + SLA escalation",
  "Enterprises with brittle manual integrations between multiple systems"),
 ("PB-SVC-CUST-MVP","MVP Web Application","Custom Development","Basic",249000,900,"3–4 Weeks",
  "A launch-ready startup MVP with authentication, core workflows and cloud deployment — with full source ownership.",
  "UI/UX implementation + core journeys","Auth, database schema, REST APIs","Production deploy + CI/CD + 2-week stabilization",
  "Startup founders validating a product without hiring a full engineering team"),
 ("PB-SVC-CUST-SAAS","SaaS Platform Development","Custom Development","Professional",449000,1620,"5–7 Weeks",
  "Subscription-ready multi-tenant SaaS with workspaces, recurring billing, usage limits, webhooks and admin controls.",
  "Multi-tenant workspaces + plan entitlements","Recurring billing (PayPal/Rapid/Stripe)","Customer portal + super-admin MRR console",
  "Founders and companies launching subscription products"),
 ("PB-SVC-CUST-ENT","Enterprise Custom Web Application","Custom Development","Enterprise",699000,2520,"6–10 Weeks",
  "Fully bespoke engineering: dashboards, portals, SaaS systems, workflow automation, APIs and enterprise administration.",
  "Custom database architecture + APIs","Multi-tenant auth + RBAC + audit","Dedicated deployment + SLA docs",
  "Enterprises needing tailored systems no off-the-shelf product covers"),
]

# White-label platform licenses (IP licensing — existing platform, near-zero marginal build)
WHITE_LABEL = [
 ("PB-WL-CRM","PlayBeat CRM Platform — White-Label License","Platform License","Basic",2400,"3–4 Weeks",
  "Your own branded lead-management SaaS (leads, segments, campaigns, multi-seat users) deployed on your domain.",
  "D1-backed lead platform with user roles","Your brand + domain deployment","Admin & agent onboarding",
  "Marketing agencies and lead-gen businesses reselling CRM capability under their own brand"),
 ("PB-WL-CRM-P","PlayBeat CRM Platform — Managed Professional","Platform License","Professional",5800,"4–6 Weeks",
  "White-label CRM plus custom lead sources, enrichment pipeline and campaign automation configured for your niche.",
  "Custom discovery sources","Enrichment + verification pipeline","Campaign automation + team training",
  "Lead-gen agencies scaling outbound for multiple clients"),
 ("PB-WL-CRM-E","PlayBeat CRM Platform — Enterprise Multi-Seat","Platform License","Enterprise",9900,"6–8 Weeks",
  "Enterprise white-label CRM: custom modules, SLA support, security review and dedicated onboarding.",
  "Custom modules + integrations","Security review + SLA","Dedicated onboarding + priority support",
  "Enterprise sales organizations and BPOs standardizing multi-team outbound"),
 ("PB-WL-COMM","PlayBeat Commerce Platform — White-Label License","Platform License","Basic",2200,"3–4 Weeks",
  "Deploy the proven PlayBeat commerce stack (storefront + admin + payment rails + catalog CMS) as your own branded store.",
  "Storefront + admin deployment on your domain","Payment rails configuration (Rapid/PayPal/manual)","Catalog import + handover docs",
  "Entrepreneurs launching a digital-products or retail store without building from zero"),
 ("PB-WL-COMM-P","PlayBeat Commerce Platform — Supplier-Integrated","Platform License","Professional",5200,"4–6 Weeks",
  "White-label commerce plus automated supplier catalog sync, margin pricing engine and Google Shopping feeds.",
  "Supplier API catalog sync (6,500+ SKU capable)","Automated margin pricing engine","Google Shopping feed automation",
  "Established digital-goods retailers automating catalog and fulfillment"),
 ("PB-WL-COMM-E","PlayBeat Commerce Platform — Enterprise Multi-Store","Platform License","Enterprise",8900,"6–8 Weeks",
  "Multi-store deployment, custom integrations, fraud workflow tuning and SLA support.",
  "Multi-store architecture","Custom gateway/integration work","SLA support + ops runbooks",
  "Marketplace operators and retail groups running multiple storefronts"),
 ("PB-WL-TV","PlayBeat LIVE TV Platform — White-Label License","Platform License","Basic",1900,"3 Weeks",
  "Your own branded streaming-subscription storefront with channel management and subscription plans.",
  "Channel/plan catalog + storefront","Subscription checkout integration","Player + line management console",
  "IPTV resellers and media entrepreneurs needing a professional storefront"),
 ("PB-WL-TV-P","PlayBeat LIVE TV Platform — Operator Edition","Platform License","Professional",4500,"4–5 Weeks",
  "White-label TV platform plus provisioning automation, reseller hierarchy and payment automation.",
  "Automated line provisioning","Reseller hierarchy + commissions","Payment + renewal automation",
  "IPTV operators managing reseller networks"),
 ("PB-WL-TV-E","PlayBeat LIVE TV Platform — Network Edition","Platform License","Enterprise",7500,"6–8 Weeks",
  "Full IPTV commerce network: multi-region plans, custom player integrations and SLA support.",
  "Multi-region plan architecture","Custom player/EPG integrations","SLA + network ops support",
  "Established IPTV networks commercializing at scale"),
 ("PB-WL-INBOX","Omnichannel Inbox Suite — White-Label License","Platform License","Basic",2100,"3–4 Weeks",
  "Branded Facebook Messenger + WhatsApp + web-inquiry inbox with reply management for client teams.",
  "Messenger/WhatsApp/web inbox","Team replies + message history","Domain + brand deployment",
  "Agencies and support teams centralizing client conversations"),
 ("PB-WL-INBOX-P","Omnichannel Inbox Suite — Automation Edition","Platform License","Professional",4800,"4–6 Weeks",
  "White-label inbox plus auto-replies, lead qualification bots and CRM webhook sync.",
  "Auto-reply + qualification bots","CRM/webhook sync","Conversation analytics",
  "Customer-service outsourcing teams standardizing channel operations"),
 ("PB-WL-INBOX-E","Omnichannel Inbox Suite — Enterprise Desk","Platform License","Enterprise",8200,"6–8 Weeks",
  "Enterprise communication desk: custom channel integrations, compliance archives and SLA support.",
  "Custom channel integrations","Compliance message archives","SLA + enterprise onboarding",
  "Multi-brand enterprises unifying customer communication"),
]

def wl_money(hours):
    cost = hours * RATE
    return cost, round(cost * 1.35 / 25) * 25
WL_HOURS = {"PB-WL-CRM":30,"PB-WL-CRM-P":55,"PB-WL-CRM-E":90,"PB-WL-COMM":26,"PB-WL-COMM-P":50,"PB-WL-COMM-E":80,
            "PB-WL-TV":20,"PB-WL-TV-P":45,"PB-WL-TV-E":70,"PB-WL-INBOX":24,"PB-WL-INBOX-P":48,"PB-WL-INBOX-E":78}

SEED_LEADS = [
 ("PB-L-0001","BARNES Dubai","Real Estate","UAE","barnes-dubai.com","Website contact form + LinkedIn","Managing partner (public site)","PB-SVC-RE-PORTAL / RE-MAPS",72,"Researched","","2026-11-25",3790,
  "Luxury Dubai brokerage; listing-heavy site without map search or agent portals. Source: barnes-dubai.com"),
 ("PB-L-0002","White & Co Real Estate","Real Estate","UAE","whiteandco.ae","Website contact + LinkedIn","Director (public site)","PB-SVC-RE-PORTAL",68,"Researched","","2026-11-25",3750,
  "Dubai brokerage; upgrade path: verified listings + per-agent lead tracking. Source: search results (Google)"),
 ("PB-L-0003","Living Learning English","Education","UK","livingenglish.com","Website contact form","Academic director (public site)","PB-SVC-EDU-LMS",64,"Researched","","2026-11-26",3600,
  "Bespoke 1:1 English courses delivered manually; LMS would scale course operations. Source: livingenglish.com"),
 ("PB-L-0004","Wimbledon School of English (Online)","Education","UK","wimbledon-school.ac.uk","Website contact form","Online programme lead (public site)","PB-SVC-EDU-AI",61,"Researched","","2026-11-26",7600,
  "Runs live online 1:1; AI language platform fits their growth. Source: wimbledon-school.ac.uk/live-online-english"),
]

# ═══════════════════════════ BUILD ═══════════════════════════
wb = Workbook()
wb.properties.creator = "Z.ai"

def sheet_title(ws, title, last_col):
    base.setup_sheet(ws, title=title, last_col=last_col)

def write_table(ws, start_row, headers, rows, widths=None, num_cols=()):
    for ci, h in enumerate(headers, 2):
        ws.cell(row=start_row, column=ci, value=h)
    base.style_header_row(ws, start_row, 2, len(headers) + 1)
    r = start_row + 1
    for ri, row in enumerate(rows):
        for ci, v in enumerate(row, 2):
            ws.cell(row=r, column=ci, value=v)
        base.style_data_row(ws, r, 2, len(headers) + 1, ri)
        for ci in num_cols:
            c = ws.cell(row=r, column=ci)
            if isinstance(c.value, (int, float)):
                c.number_format = '#,##0'
                c.alignment = base.align_number()
        r += 1
    if widths:
        for ci, w in enumerate(widths, 2):
            ws.column_dimensions[get_column_letter(ci)].width = w
    return r

# ---------- Sheet 1: Mission & Overview ----------
ws = wb.active
ws.title = "Mission & Overview"
sheet_title(ws, "PlayBeat Digital — Autonomous Sales Operation Master Plan", 8)
meta = [
 ("Prepared by", "Chief Autonomous Sales Agent (AI) — operation run inside the PlayBeat Digital platform"),
 ("Mission", "Turn the PlayBeat Digital engineering portfolio into a scalable international revenue engine: DISCOVER → AUDIT → VALUE → PRICE → CATALOG → IDENTIFY BUYERS → OUTREACH → DEMONSTRATE → NEGOTIATE → CLOSE → COLLECT USDT → DELIVER → REPORT → OPTIMIZE."),
 ("Commercial inventory", f"31 published B2B services (10 categories) · 4 white-label platform licenses (12 SKUs) · 27 curated digital products + 6,523-SKU affiliate inventory · LIVE TV (16 channels, 3 plans)"),
 ("Platform replacement value", f"${PLATFORM_TOTAL_COST:,} (ESTIMATE: {PLATFORM_TOTAL_H}h × ${RATE}/h blended senior rate) — already built; every sale leverages this IP"),
 ("Daily targets (owner-set)", "3 confirmed paying customers/day · ≥ $1,000 verified revenue/day · $30,000/month · 90 transactions/month"),
 ("Target math", "Avg needed per sale = $333. Every Basic-tier deal ($1,400 intl / $540 PK list) clears the daily floor; any tier mix at 3 sales/day yields $1,620–$3,780/day."),
 ("Reality note", "3 closes/day from solo outbound requires ~170 personalized contacts/day. Achieved through channel leverage: personalized outreach (40–60/day) + marketplace proposals + inbound + high-ACV white-label deals (1 Enterprise deal ≈ 10 target-days). The daily report tracks ACTUALS — targets are never reported as achieved."),
 ("Truth rules", "A sale counts ONLY when: customer agreed → USDT received → transaction verified on-chain → customer registered in CRM → delivery initiated. Verbal commitments, invoices and unpaid orders are NEVER reported as revenue."),
 ("Requires owner input (BLOCKED items)", "RESOLVED 2026-11-26: 1) USDT receiving address assigned — official PlayBeat wallet on TRON (TRC-20): TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59, live in the worker (config + on-chain verification endpoints). Still required: 2) approved outbound sender channel (email domain / LinkedIn account / WhatsApp Business) · 3) GitHub organization access for org-wide audit · 4) authorization of discount limits below"),
]
r = write_table(ws, 4, ["Item", "Detail"], meta, [30, 120])
ws.cell(row=r + 1, column=2, value="Operating schedule and daily report format: see 'Daily Ops & Report' sheet. Pipeline truth: 'Pipeline Starter' + CRM CSV export.").font = base.font_caption()

# ---------- Sheet 2: Asset Audit ----------
ws = wb.create_sheet("Asset Audit")
sheet_title(ws, "Phase 1 — Asset Audit & Cost Analysis (ESTIMATE: $35/h blended senior South-Asia rate)", 8)
rows = []
for name, loc, stack, status, h in PLATFORM_HOURS:
    rows.append((name, loc, stack, status, h, h * RATE, h * RATE, "—"))
rows.append(("TOTAL — platform replacement cost", "", "", "", PLATFORM_TOTAL_H, PLATFORM_TOTAL_COST, PLATFORM_TOTAL_COST, "—"))
r = write_table(ws, 4, ["Asset (component)", "Location / reference", "Stack", "Commercial readiness", "Est. dev hours", "Est. dev cost USD", "Replacement cost USD", "Monthly operating cost USD"],
    rows[:-1], [52, 34, 34, 30, 12, 14, 14, 14], num_cols=(6, 7, 8))
# total row
for ci, v in enumerate(rows[-1], 2):
    ws.cell(row=r, column=ci, value=v)
base.style_total_row(ws, r, 2, 9)
for ci in (6, 7, 8):
    ws.cell(row=r, column=ci).number_format = '#,##0'
r += 2
notes = [
 "Cost basis: blended $35/h senior South-Asia market rate — internal ESTIMATE, not documented historical spend.",
 "Original historical development cost is not documented in the repository; only replacement estimates are shown.",
 "Categories: Ready-to-sell software · SaaS/white-label products · AI & automation · Business management systems · Websites & web apps · APIs & backend · Industry-specific solutions · Internal tools/IP.",
 "Operating costs run on free/low-tier Cloudflare (Workers/KV/D1); typical incremental cost per delivered client: $5–$25/mo hosting (ESTIMATE).",
]
for n in notes:
    ws.cell(row=r, column=2, value=n).font = base.font_caption()
    r += 1

# ---------- Sheet 3: Commercial Catalog ----------
ws = wb.create_sheet("Commercial Catalog")
sheet_title(ws, "Phase 3 — Commercial Product Catalog (international B2B pricing, USD)", 10)
headers = ["SKU", "Product", "Category", "Tier", "Business outcome (description)", "Main features", "Problems solved", "Target industry", "Ideal customer", "Deployment model",
           "Intl price USD", "Storefront list USD", "Min acceptable USD", "Delivery", "Support", "Purchase instructions"]
CAT_INDUSTRY = {
    "Business Websites": "Cross-industry", "E-Commerce": "Retail & D2C", "CRM & Operations": "Cross-industry B2B",
    "Lead Generation": "B2B services & agencies", "Real Estate": "Real estate", "Education": "Education & training",
    "FinTech / Dashboards": "Financial services", "Admin Systems": "Cross-industry", "Automation": "Cross-industry",
    "Custom Development": "Startups & enterprises", "Platform License": "Agencies, operators & resellers",
}
PROBLEMS = {
    "Basic": "Manual work, weak online presence, scattered customer data, slow follow-up",
    "Professional": "Fragmented systems, unautomated growth loops, capacity limits of manual operations",
    "Enterprise": "Multi-branch/enterprise complexity, governance gaps, integration debt",
}
catrows = {}
for sku, name, cat, tier, pkr, usd, dl, outcome, f1, f2, f3, icp in SERVICES:
    catrows.setdefault(cat, []).append((sku, name, cat, tier, pkr, usd, dl, outcome, (f1, f2, f3), icp))
rows = []
for cat in CATS:
    cost, intl, floor = tier_money(cat)
    for sku, name, c, tier, pkr, usd, dl, outcome, feats, icp in catrows[cat]:
        rows.append((sku, name, c, tier, outcome, " · ".join(feats), PROBLEMS[tier], CAT_INDUSTRY[c], icp,
                     "Cloud (Cloudflare/Vercel) — managed deploy", intl[tier], usd, floor[tier], dl,
                     "30d defect fix (Basic) · 90d + config help (Pro) · SLA + priority (Ent)",
                     "Quote via playbeat.digital/services or direct sales contact → USDT/PayPal/bank per invoice"))
cost_wl, _, _ = tier_money("Business Websites")
for sku, name, cat, tier, price, dl, outcome, f1, f2, f3, icp in WHITE_LABEL:
    c, fl = wl_money(WL_HOURS[sku])
    rows.append((sku, name, cat, tier, outcome, " · ".join((f1, f2, f3)), "Build-vs-buy cost & time-to-market", CAT_INDUSTRY[cat], icp,
                 "Your domain, self-hosted or managed", price, "—", fl, dl,
                 "90d defect fix + updates (Pro/Ent: SLA + priority)", "Direct sales contact → USDT per invoice"))
r = write_table(ws, 4, headers, rows, [16, 34, 16, 12, 46, 40, 26, 20, 34, 22, 11, 11, 11, 12, 26, 26], num_cols=(12, 13, 14))
ws.cell(row=r + 1, column=2, value="Each product family is offered in three tiers (Basic / Professional / Enterprise = one row each). Prices are international B2B USD; 'Storefront list' is the live playbeat.digital/services PK-market price. Sales may never go below Min acceptable without owner approval.").font = base.font_caption()
ws.freeze_panes = "D5"

# ---------- Sheet 4: Valuation & Pricing ----------
ws = wb.create_sheet("Valuation & Pricing")
sheet_title(ws, "Phase 2 — Valuation, Cost Basis & Pricing Model (all cost figures are ESTIMATES)", 9)
rows = []
for cat in CATS:
    ex, _ = CATS[cat]
    cost, intl, floor = tier_money(cat)
    for i, t in enumerate(["Basic", "Professional", "Enterprise"]):
        margin = round((intl[t] - cost[t]) / intl[t] * 100)
        profit = intl[t] - cost[t]
        rows.append((cat, t, TIER_HOURS[t] + (ex if t == "Enterprise" else 0), cost[t], floor[t], intl[t], profit, f"{margin}%", CAT_INDUSTRY[cat]))
r = write_table(ws, 4, ["Category", "Tier", "Marginal delivery hours", "Marginal cost USD", "Min acceptable (floor) USD", "Recommended intl price USD", "Gross profit USD", "Gross margin", "Target industry"],
    rows, [22, 14, 14, 14, 16, 16, 13, 11, 22], num_cols=(4, 5, 6, 7, 8))
r += 1
ws.cell(row=r, column=2, value="White-label platform licenses (existing IP licensed, near-zero marginal build — highest margin)").font = base.font_subheader()
r += 1
rows = []
for sku, name, cat, tier, price, dl, outcome, f1, f2, f3, icp in WHITE_LABEL:
    c, fl = wl_money(WL_HOURS[sku])
    rows.append((sku, name, tier, WL_HOURS[sku], c, fl, price, price - c, f"{round((price - c) / price * 100)}%"))
r = write_table(ws, r, ["SKU", "Product", "Tier", "Delivery hours", "Marginal cost USD", "Min acceptable USD", "Price USD", "Gross profit USD", "Gross margin"],
    rows, [16, 40, 14, 12, 14, 14, 12, 13, 11], num_cols=(5, 6, 7, 8, 9))
for n in [
  "Pricing reflects commercial value (business outcomes), not lines of code. Cost basis = marginal delivery hours on top of the existing platform IP (one-time replacement value $" + f"{PLATFORM_TOTAL_COST:,}" + ", already invested).",
  "Floor rule: never sell below 'Min acceptable' without written owner approval. No exclusivity or IP transfer is ever offered unless expressly authorized.",
  "Recurring revenue candidates (future): managed hosting $29–$99/mo, support retainers $99–$499/mo, CRM seat licenses $9–$29/user/mo. NOT counted as received cash until invoiced and paid.",
]:
    ws.cell(row=r + 1, column=2, value=n).font = base.font_caption()
    r += 1

# ---------- Sheet 5: Buyer Discovery & ICP ----------
ws = wb.create_sheet("Buyer Discovery & ICP")
sheet_title(ws, "Phase 4 — Global Buyer Discovery: ICPs, Channels & Qualification", 8)
icp_rows = [
 ("CRM & Operations / Omnichannel", "Real estate, logistics, professional services, healthcare admins (compliance-aware), education admin", "US, UK, UAE/GCC, AU, PK enterprise", "Ops director / Sales manager / Founder", "Leads lost across WhatsApp/email; no pipeline visibility; slow response", "CRM-DASH, CRM-SALES, CRM-OMNI, CRM-ENT, PB-WL-CRM*"),
 ("Lead Generation", "Marketing agencies, BPOs, recruiting firms, B2B sales consultancies", "US, UK, CA, UAE, AU", "Agency owner / Head of growth", "Manual prospect list building; unverified contact data; low reply rates", "LEAD-DASH, LEAD-AUTO, LEAD-PULSE, PB-WL-CRM*"),
 ("Real Estate", "Brokerages, developers, property portals (Dubai/GCC high-density markets)", "UAE, PK (Karachi/Islamabad/Lahore), UK", "Brokerage principal / Marketing head", "Listings buried in PDFs/images; no agent lead tracking; no map search", "RE-AGENCY, RE-PORTAL, RE-MAPS"),
 ("Education", "Tutoring academies, language schools, edtech startups, corporate L&D", "UK, US, GCC, PK, SEA", "Founder / Academic director", "Courses sold manually; no student portal; certificates not verifiable", "EDU-WEB, EDU-LMS, EDU-AI"),
 ("E-Commerce", "Retail/D2C brands, digital-goods resellers, marketplace founders", "US, UK, GCC, PK, worldwide", "E-commerce manager / Founder", "Low checkout completion; manual key/fulfillment; no unified admin", "EC-STORE, EC-DIGI, EC-PLAT, EC-MULTI, PB-WL-COMM*"),
 ("FinTech / Dashboards", "Trading communities, finance teams, fintech startups (compliance-aware)", "US, UK, EU, GCC", "CFO / Product owner", "Spreadsheet reconciliation; no real-time KPIs; no auditable ledgers", "FIN-DASH, FIN-ASSET, FIN-PLAT"),
 ("Business Websites & Portals", "Professional firms (legal, consulting, clinics), SMEs", "US, UK, GCC, PK", "Owner / Marketing manager", "Outdated site, no lead routing, no client self-service", "BW-CORP, BW-CMS, BW-PORTAL"),
 ("Automation", "Any SMB with manual cross-app processes; e-commerce ops teams", "Worldwide", "Founder / Ops manager", "Copy-paste between systems; slow customer updates; billing errors", "AUTO-WF, AUTO-CRM, AUTO-ENT"),
]
r = write_table(ws, 4, ["Product line", "Target industries", "Priority geographies", "Decision-maker", "Pain points (outreach hook)", "Best-fit SKUs"],
    icp_rows, [30, 40, 24, 26, 40, 30])
r += 1
ws.cell(row=r, column=2, value="Authorized prospecting channels & sources").font = base.font_subheader()
r += 1
ch_rows = [
 ("Official business directories", "Dubai Land Department licensed brokers list (dubailand.gov.ae), trade registries, chamber-of-commerce member lists", "Verified, high-authority lead source", "High"),
 ("Agency directories", "Propsearch A–Z Dubai agencies list; Clutch / GoodFirms / DesignRush agency listings", "Firms already buying tech services", "High"),
 ("LinkedIn", "Sales Navigator / advanced people+company search by ICP title; company pages & jobs signals (hiring = budget)", "Decision-maker identification", "High"),
 ("Marketplaces (inbound+outbound)", "Upwork / Freelancer / Fiverr Pro project listings matching catalog SKUs", "Buyers with live budget & intent", "High"),
 ("Startup & app directories", "Product Hunt, IndieHackers, BetaList, startup directories (new launches need MVP/SaaS builds)", "MVP + SaaS custom-dev SKUs", "Medium"),
 ("Public procurement / tenders", "Government e-procurement portals (PPRA Pakistan, national e-proc portals) for web/portal tenders", "Larger deals, slower cycles", "Medium"),
 ("Industry communities", "Reddit/Slack/Discord industry groups, Facebook business groups, local business networks", "Warm conversations, no cold blasting", "Medium"),
 ("Storefront inbound", "playbeat.digital/services inquiry forms + Meta channels (Messenger/WhatsApp) + AdSense traffic", "Warm leads, lowest CAC", "High"),
]
r = write_table(ws, r, ["Channel", "Sources / method", "Why it works", "Priority"], ch_rows, [30, 60, 40, 10])
r += 1
ws.cell(row=r, column=2, value="Qualification scorecard (record in CRM; every lead scored 0–100)").font = base.font_subheader()
r += 1
q_rows = [
 ("Need (0–30)", "Demonstrable pain matching a catalog SKU", "30 = pain visible publicly (job posts, old site, manual processes)"),
 ("Authority (0–25)", "Decision-maker identified & reachable via public channel", "25 = owner/principal identified"),
 ("Budget (0–25)", "Signals of tech spend (hiring, ads running, agency tools, funded startup)", "25 = active spend signals"),
 ("Timing (0–20)", "Trigger events (launch, funding, expansion, redesign, compliance deadline)", "20 = recent trigger"),
]
r = write_table(ws, r, ["Component", "What we assess", "Top score criteria"], q_rows, [22, 52, 52])
ws.cell(row=r + 1, column=2, value="Score bands: 80–100 = Priority (outreach today) · 60–79 = Qualified (this week) · 40–59 = Nurture · <40 = Archive. Compliance: public business info only; opt-out honored immediately (CRM has emailOptIn/whatsappOptIn/doNotContact fields); no bulk unsolicited blasts — every message personalized.").font = base.font_caption()

# ---------- Sheet 6: Sales Pipeline & CRM ----------
ws = wb.create_sheet("Sales Pipeline & CRM")
sheet_title(ws, "Phase 12 — Sales CRM: Pipeline Stages, Fields & Mapping to PlayBeat Platform", 7)
stages = ["New prospect","Researched","Qualified","Contacted","Interested","Demonstration scheduled","Proposal submitted","Negotiation","Payment pending","Payment confirmed","Delivery in progress","Delivered","Completed"]
r = write_table(ws, 4, ["#", "Stage", "Entry criteria", "Owner action"], 
    [(i+1, stages[i], crit, act) for i,(crit,act) in enumerate([
    ("Company identified from ICP research","Log in CRM with source"),
    ("Business model + pain verified via public info","Score with scorecard"),
    ("Score ≥ 60","Assign to outreach queue"),
    ("First personalized message sent via approved channel","Log date + message"),
    ("Prospect replied with interest","Book demo / qualify further"),
    ("Demo scheduled","Prepare demo env + tailored deck"),
    ("Quotation sent (SKU, tier, floor respected)","Follow up in 48h"),
    ("Terms/discount discussion within limits","Get written acceptance"),
    ("USDT/payment reference issued, awaiting on-chain verification","Monitor explorer, never trust screenshots"),
    ("Transaction verified on-chain + recorded","Register customer, start delivery"),
    ("Delivery checklist executed","Configure, deploy, document"),
    ("Customer confirmed acceptance","Request testimonial/referral"),
    ("All deliverables + docs handed over","Close + post-sale follow-up in 14d"),
    ])], [5, 26, 52, 38])
r += 1
ws.cell(row=r, column=2, value="CRM fields per lead (already implemented in the PlayBeat CRM Platform D1 schema — zero new tooling needed)").font = base.font_subheader()
r += 1
f_rows = [
 ("Lead ID, businessName, contactPerson, email, whatsapp, phone", "Identity & channels", "crm-d1-schema.sql → Lead table"),
 ("country, state, city, category, industry, website, source", "Firmographics & provenance", "Same"),
 ("score, status, tags", "Qualification & pipeline stage", "Same — score INTEGER 0–100"),
 ("emailOptIn, whatsappOptIn, doNotContact, emailVerified, whatsappAvailable", "Compliance flags (outreach gating)", "Same — doNotContact honored globally"),
 ("assignedTo, assignedToName, lastContacted, lastReplied, notes", "Operations & follow-up", "Same"),
 ("Expected transaction value, outcome (won/lost/inactive)", "Forecasting & analysis", "Extended on Lead table + separate LostLead log"),
]
r = write_table(ws, r, ["Fields", "Purpose", "Where"], f_rows, [52, 40, 34])
ws.cell(row=r + 1, column=2, value="Starter pipeline ships in 'Pipeline Starter' sheet + playbeat-sales-crm.csv (import-ready). Lost/inactive leads are kept with outcome tags for win-loss analysis.").font = base.font_caption()

# ---------- Sheet 7: Outreach Playbook ----------
ws = wb.create_sheet("Outreach Playbook")
sheet_title(ws, "Phase 5 — Outbound Sales Playbook (personalized, compliant, honest)", 7)
r = 4
ws.cell(row=r, column=2, value="Non-negotiable rules").font = base.font_subheader(); r += 1
rules = [
 "Every message references something TRUE and specific about the prospect's business — no generic spam, no bulk blasts.",
 "Never misrepresent functionality, client results, certifications or client logos. No fabricated case studies.",
 "Honor opt-outs instantly (CRM doNotContact flag). Respect LinkedIn/email platform terms and anti-spam law (CAN-SPAM/GDPR/PECR): identify sender, include opt-out, no misleading subject lines.",
 "Volume guardrail: max 40–60 new personalized contacts/day across all channels; prioritize score 80+ leads.",
 "Claims only from the catalog sheet. Delivery timelines and support terms quoted exactly as listed.",
]
for i, t in enumerate(rules, 1):
    ws.cell(row=r, column=2, value=f"{i}. {t}").font = base.font_body()
    base.style_data_row(ws, r, 2, 3, i - 1)
    ws.cell(row=r, column=3, value="")
    r += 1
r += 1
ws.cell(row=r, column=2, value="Message templates (adapt every bracket to the actual prospect — never send unedited)").font = base.font_subheader(); r += 1
tpl = [
 ("First touch (email/LinkedIn)", "Subject: [specific observation about their business]\n\nHello [Name],\n\nI came across [Company] — [1 sentence proving you looked: e.g. 'your listings team manages 400+ properties, but enquiry routing is form-based'].\n\nWe build ready-to-deploy [category] systems — e.g. [SKU one-liner with outcome]. For a [their-type] business this typically means [concrete benefit: faster response, fewer missed leads, automated delivery].\n\nWorth a 15-minute walkthrough? I can show the exact workflow on your use case.\n\n[Sender], PlayBeat Digital · playbeat.digital"),
 ("Follow-up 1 (day 4)", "Hello [Name],\n\nQuick addition: [one new proof point — 2-min Loom of the exact module, or a one-page outline]. No reply needed if the timing's off — I'll close the loop.\n\n[Sender]"),
 ("Follow-up 2 (day 10, breakup)", "Hello [Name],\n\nLast note from me — if [pain point] isn't a priority this quarter I'll leave it here. If it ever moves up the list, the [SKU] deployment takes [timeline] end to end. Good luck with [initiative].\n\n[Sender]"),
 ("Demo invite", "Hello [Name],\n\nGreat speaking with you. Proposed agenda for [day/time]: (1) your current [process], (2) live walkthrough of [SKU] mapped to it, (3) deployment plan + timeline, (4) commercial options. 30 minutes, [video link]. Confirm or suggest another slot.\n\n[Sender]"),
 ("Quotation / close", "Hello [Name],\n\nThank you for the session. Quotation: [SKU — tier] at $[amount], includes [deliverables from catalog], delivered [timeline], support [terms]. Payment: USDT (TRC-20 only) to the official PlayBeat wallet TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59 with unique reference PB-[date]-[id] — send exactly $[amount] — or PayPal invoice.\n\nLicense: commercial deployment rights; source IP stays with PlayBeat Digital unless separately agreed. Reply confirming acceptance and I'll issue the payment reference.\n\n[Sender]"),
]
r = write_table(ws, r, ["Stage", "Template"], tpl, [26, 110])
for row in range(6, r):
    ws.cell(row=row, column=3).alignment = Alignment(wrap_text=True, vertical="top")
r += 1
ws.cell(row=r, column=2, value="Objection handling").font = base.font_subheader(); r += 1
obj = [
 ("Too expensive", "Reframe vs cost of the problem (hours lost, missed leads). Offer Basic tier or phased scope; never below floor."),
 ("Why not Upwork/freelancer?", "Productized delivery on a proven platform: fixed scope, fixed timeline, deployed + documented, not a code project you must manage."),
 ("Can you customize X?", "Professional/Enterprise tiers include customization. Only commit to what's in the catalog or explicitly scoped in writing."),
 ("Who owns the code?", "License model: commercial deployment rights; IP stays with PlayBeat unless separately authorized. Stated before payment."),
 ("Trust / who are you?", "Live product proof: playbeat.digital storefront + admin demo on request; verifiable delivery checklist; milestone payment option for Enterprise."),
 ("Need it cheaper", "Discount limits: Basic ≤10%, Professional ≤12%, Enterprise ≤15% — and never below the floor. Beyond that: owner approval required."),
]
r = write_table(ws, r, ["Objection", "Response strategy"], obj, [26, 110])

# ---------- Sheet 8: USDT Payment Policy ----------
ws = wb.create_sheet("USDT Payment Policy")
sheet_title(ws, "Phase 7 — USDT Payment Collection & Verification Policy", 7)
r = write_table(ws, 4, ["#", "Requirement", "Status / rule"], [
 (1, "Approved PlayBeat business wallet infrastructure", "CONFIGURED 2026-11-26 — official receiving wallet (Binance deposit address) on TRON (TRC-20): TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59. Live config endpoint: GET https://playbeat.digital/api/payments/usdt/config. The agent NEVER creates, holds or exposes private keys/seed phrases."),
 (2, "Accepted networks", "AUTHORIZED: TRON (TRC-20) only. Never quote ERC-20/BEP-20 to this address; Binance credits only TRC-20 USDT reliably. One network per invoice, stated explicitly."),
 (3, "Unique payment reference per order", "Reference scheme PB-YYYYMMDD-NNN recorded in CRM; customer asked to match the exact amount to the cent (e.g. 3,417.00) so the on-chain tx is identifiable."),
 (4, "Token contract check", "Verify the USDT contract for the authorized network on the block explorer before confirming (protects against fake-token lookalikes)."),
 (5, "Amount verification", "Explorer value must equal invoiced amount (tolerance: none beyond network rounding, as agreed on the invoice)."),
 (6, "Confirmation policy", "TRON: transaction must be solidified on the TRON solidity node (~19+ confirmations, above the 15-confirmation minimum). Enforced by GET /api/payments/usdt/verify?txid=<hash>&minAmount=<amount> (admin session required) on playbeat.digital — verified:true is the go signal. Explorer status must be SUCCESS before any delivery starts."),
 (7, "Proof standard", "Explorer transaction hash is the ONLY accepted proof. Screenshots and customer statements are NEVER sufficient."),
 (8, "Recording", "Tx hash, amount, network, timestamp, USD equivalent at receipt stored in CRM + daily report."),
 (9, "Receipt to customer", "Written payment confirmation + order registration + delivery checklist start."),
 (10, "Refunds / fund movement", "NEVER automatic. Owner authorization required for any refund, transfer or redistribution."),
], [5, 44, 92])
ws.cell(row=r + 1, column=2, value="Worker note (deployed 2026-11-26, version 674ab2d8): the USDT rail is LIVE on the playbeat-digital worker — GET /api/payments/usdt/config (public: address + instructions) and GET /api/payments/usdt/verify?txid=<hash>&minAmount=<amount> (admin-only: checks recipient, USDT token, amount threshold, execution SUCCESS and TRON solidity finality via TronGrid). Crypto (USDT) manual orders now embed the official address in paymentAddress + statusDetail. Optional hardening: set the TRONGRID_API_KEY worker secret for higher TronGrid rate limits.").font = base.font_caption()

# ---------- Sheet 9: Daily Ops & Report ----------
ws = wb.create_sheet("Daily Ops & Report")
sheet_title(ws, "Phase 11/13 — Daily Operating Schedule & Performance Report Format", 7)
r = write_table(ws, 4, ["Block", "Focus", "Concrete tasks", "Output"], [
 ("Morning", "Product & market preparation", "Review catalog availability (playbeat.digital live) · review existing leads + replies · pick top-scored prospects · prepare personalized campaigns", "Today's outreach queue (20–40 leads)"),
 ("Midday", "Lead generation & outreach", "Discover new companies from ICP channels · research + score · send approved personalized outreach · respond to all inquiries within 4h", "CRM updated: new prospects, contacts sent"),
 ("Afternoon", "Conversion & negotiation", "Run demos · handle objections (sheet above) · send quotations within limits · follow up every open proposal", "Proposals sent, negotiations advanced"),
 ("Evening", "Payments & delivery", "Verify pending USDT payments on explorers · register confirmed sales · start onboarding/delivery · update CRM · produce daily report", "Daily report (format below)"),
], [12, 26, 74, 30])
r += 1
ws.cell(row=r, column=2, value="Daily report format (distinguishes targets from verified actuals — no fabrication)").font = base.font_subheader(); r += 1
rep = ["PLAYBEAT DIGITAL — DAILY SALES REPORT", "Date:", "1. Repositories/assets audited (cumulative)", "2. Commercial products cataloged", "3. New buyers identified", "4. Qualified leads (score ≥60)",
 "5. Outreach messages sent", "6. Responses received", "7. Demonstrations completed", "8. Proposals submitted", "9. Negotiations active", "10. Confirmed sales (verified payments only)",
 "11. USDT received (USD equivalent)", "12. Transaction hashes (explorer-verified)", "13. Products sold", "14. Customers onboarded", "15. Solutions delivered",
 "16. Outstanding payments (invoiced, unverified)", "17. Pending deliveries", "18. Lost opportunities (+ reason)", "19. Problems encountered", "20. Tomorrow's priorities",
 "Targets: 3 sales / $1,000 — ACTUAL: [x] sales / $[y] verified · GAP: [honest analysis + plan]"]
for i, t in enumerate(rep, 1):
    ws.cell(row=r, column=2, value=t).font = base.font_body()
    base.style_data_row(ws, r, 2, 3, i - 1)
    ws.cell(row=r, column=3, value="")
    r += 1
ws.cell(row=r + 1, column=2, value="Revenue truth: only explorer-verified USDT counts toward the daily target. Always separate: received / invoiced / expected / pending / refunded.").font = base.font_caption()

# ---------- Sheet 10: Pipeline Starter ----------
ws = wb.create_sheet("Pipeline Starter")
sheet_title(ws, "Pipeline Starter — Seed Leads (stage: Researched — NO contact made yet) + Directory Channels", 8)
rows = []
for lid, co, ind, ctry, web, ch, dm, prod, sc, st, lastc, nextf, val, note in SEED_LEADS:
    rows.append((lid, co, ind, ctry, web, ch, dm, prod, sc, st, lastc, nextf, val, note))
r = write_table(ws, 4, ["Lead ID", "Company", "Industry", "Country", "Website", "Contact channel", "Decision-maker (public)", "Product of interest", "Score", "Stage", "Last contact", "Next follow-up", "Expected value USD", "Notes / source"],
    rows, [11, 24, 13, 9, 22, 24, 24, 24, 7, 12, 11, 12, 12, 44], num_cols=(10, 14))
r += 1
ws.cell(row=r, column=2, value="Directory channels to mine daily (not companies — reusable lead sources)").font = base.font_subheader()
r += 1
r = write_table(ws, r, ["Channel", "URL / location", "Yields", "Priority"], [
 ("Dubai Land Department — licensed brokers directory", "dubailand.gov.ae → e-services → licensed brokerage companies", "Hundreds of licensed Dubai brokerages (RE SKUs)", "Daily"),
 ("Propsearch — Dubai agencies A–Z directory", "propsearch.ae agencies directory", "Full A–Z list of advertising Dubai agencies", "Daily"),
 ("Clutch / GoodFirms — agency directories", "clutch.co / goodfirms.co filters by industry+country", "Agencies & software buyers worldwide (CRM/automation SKUs)", "Daily"),
 ("Upwork / Freelancer — live project listings", "upwork.com / freelancer.com searches per SKU keyword", "Buyers with live budget (proposal per catalog SKU)", "Daily"),
], [40, 44, 44, 10])
ws.cell(row=r + 1, column=2, value="All seed leads sourced from public listings (search results dated 2026-11-24, sources in Notes). Stage will advance ONLY via approved channels. Export: playbeat-sales-crm.csv").font = base.font_caption()

wb.save(OUT)

# CSV export (import-ready CRM)
with open(CSV_OUT, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["leadId","businessName","industry","country","website","contactChannel","decisionMaker","productOfInterest","score","status","lastContacted","nextFollowUp","expectedValueUsd","notes"])
    for row in SEED_LEADS:
        w.writerow(row)
print("WROTE", OUT)
print("WROTE", CSV_OUT)
print("platform hours:", PLATFORM_TOTAL_H, "cost:", PLATFORM_TOTAL_COST)
print("products:", len(SERVICES), "services +", len(WHITE_LABEL), "white-label SKUs")
