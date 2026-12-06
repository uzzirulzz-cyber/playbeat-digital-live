# PlayBeat Digital — Storefront product links (all 155 products)

Generated 2026-12-01 (sandbox ops run). Source of truth: live catalog
`https://playbeat.digital/api/storefront/catalog` (fetched 2026-12-02 UTC during the run).
Every URL verified **HTTP 200 (155/155)** and the product-detail behavior verified live in a
real browser on representative products of all three sections.

## What changed today (deep links made to work)

Before this run, `/product/<SKU>` links existed in the Google Shopping feed and the site's own
code but did **not open the product page** — the SPA ignored the URL on load (service SKUs were
cleared by a catalog-loading race; TV plans were never handled) and clicking a product never
updated the URL. Fixes deployed to the storefront worker (version `a1c91f4e`, bundle md5
`2bf99435…`, backup kept at `pbwork/index-CB80RdSZ.js.pre-product-links-20261201.bak`):

1. Loading `/product/<SKU>` now opens the correct product detail — digital products and business
   services open the detail dialog; LIVE TV plans land on the LIVE TV section (plans are bought
   from their cards; no detail dialog exists for them by design).
2. Clicking any product now rewrites the URL to `/product/<SKU>` — every product you browse has
   a shareable link.

Verified live: `PB-SVC-BW-PORTAL` (service dialog opens), `PB-DIG-101` (digital dialog opens),
`PB-TV-XTREAM-1M` (lands on LIVE TV), and click→URL sync on both a digital and a service card.

## Link pattern

- Clean: `https://playbeat.digital/product/<SKU>`
- Campaign-tagged: append `?utm_source=<channel>&utm_medium=cpc` (same pattern already used by
  the Google Shopping feed).
- Full affiliate inventory (6,520 further SKUs, index at `/data/storefront-index.json`) uses the
  same pattern with its `EF-…` SKUs / public codes.

## Business Services — 32 (the B2B catalog used in outreach/quotations)

| # | Product | SKU | Price (USD / PKR) | Link |
| --- | --- | --- | --- | --- |
| 1 | Premium Corporate Business Website | `PB-SVC-BW-CORP` | $540.00 · PKR 149,000 | https://playbeat.digital/product/PB-SVC-BW-CORP |
| 2 | Enterprise Company Website + Admin CMS | `PB-SVC-BW-CMS` | $900.00 · PKR 249,000 | https://playbeat.digital/product/PB-SVC-BW-CMS |
| 3 | Custom Multi-page Business Portal | `PB-SVC-BW-PORTAL` | $1,080.00 · PKR 299,000 | https://playbeat.digital/product/PB-SVC-BW-PORTAL |
| 4 | Premium E-Commerce Store | `PB-SVC-EC-STORE` | $720.00 · PKR 199,000 | https://playbeat.digital/product/PB-SVC-EC-STORE |
| 5 | Digital Products Marketplace | `PB-SVC-EC-DIGI` | $990.00 · PKR 275,000 | https://playbeat.digital/product/PB-SVC-EC-DIGI |
| 6 | Premium E-Commerce Platform (Products + Services + Admin CMS) | `PB-SVC-EC-PLAT` | $1,080.00 · PKR 299,000 | https://playbeat.digital/product/PB-SVC-EC-PLAT |
| 7 | Multi-category Marketplace + Admin | `PB-SVC-EC-MULTI` | $1,440.00 · PKR 399,000 | https://playbeat.digital/product/PB-SVC-EC-MULTI |
| 8 | Business CRM Dashboard | `PB-SVC-CRM-DASH` | $810.00 · PKR 225,000 | https://playbeat.digital/product/PB-SVC-CRM-DASH |
| 9 | Sales + Leads CRM | `PB-SVC-CRM-SALES` | $1,080.00 · PKR 299,000 | https://playbeat.digital/product/PB-SVC-CRM-SALES |
| 10 | Omnichannel CRM — Email + WhatsApp + Leads | `PB-SVC-CRM-OMNI` | $1,620.00 · PKR 449,000 | https://playbeat.digital/product/PB-SVC-CRM-OMNI |
| 11 | Enterprise Operations & Communication CRM | `PB-SVC-CRM-ENT` | $2,160.00 · PKR 599,000 | https://playbeat.digital/product/PB-SVC-CRM-ENT |
| 12 | Lead Management Dashboard | `PB-SVC-LEAD-DASH` | $720.00 · PKR 199,000 | https://playbeat.digital/product/PB-SVC-LEAD-DASH |
| 13 | Automated Lead Intelligence Platform | `PB-SVC-LEAD-AUTO` | $1,260.00 · PKR 349,000 | https://playbeat.digital/product/PB-SVC-LEAD-AUTO |
| 14 | Enterprise Lead Pulse System | `PB-SVC-LEAD-PULSE` | $1,980.00 · PKR 549,000 | https://playbeat.digital/product/PB-SVC-LEAD-PULSE |
| 15 | Real Estate Agency Website | `PB-SVC-RE-AGENCY` | $720.00 · PKR 199,000 | https://playbeat.digital/product/PB-SVC-RE-AGENCY |
| 16 | Property Listing Portal + Admin | `PB-SVC-RE-PORTAL` | $1,260.00 · PKR 349,000 | https://playbeat.digital/product/PB-SVC-RE-PORTAL |
| 17 | Premium Property Marketplace + Maps/Agents | `PB-SVC-RE-MAPS` | $1,790.00 · PKR 499,000 | https://playbeat.digital/product/PB-SVC-RE-MAPS |
| 18 | Online Course Website | `PB-SVC-EDU-WEB` | $720.00 · PKR 199,000 | https://playbeat.digital/product/PB-SVC-EDU-WEB |
| 19 | Learning Management System (LMS) | `PB-SVC-EDU-LMS` | $1,260.00 · PKR 349,000 | https://playbeat.digital/product/PB-SVC-EDU-LMS |
| 20 | AI Language Learning Platform | `PB-SVC-EDU-AI` | $1,790.00 · PKR 499,000 | https://playbeat.digital/product/PB-SVC-EDU-AI |
| 21 | Financial Analytics Dashboard | `PB-SVC-FIN-DASH` | $900.00 · PKR 249,000 | https://playbeat.digital/product/PB-SVC-FIN-DASH |
| 22 | Digital Asset Market Dashboard | `PB-SVC-FIN-ASSET` | $1,260.00 · PKR 349,000 | https://playbeat.digital/product/PB-SVC-FIN-ASSET |
| 23 | Custom FinTech Web Platform | `PB-SVC-FIN-PLAT` | $2,160.00 · PKR 599,000 | https://playbeat.digital/product/PB-SVC-FIN-PLAT |
| 24 | Custom Admin Dashboard | `PB-SVC-ADM-DASH` | $540.00 · PKR 149,000 | https://playbeat.digital/product/PB-SVC-ADM-DASH |
| 25 | Enterprise Admin Panel + RBAC | `PB-SVC-ADM-RBAC` | $1,080.00 · PKR 299,000 | https://playbeat.digital/product/PB-SVC-ADM-RBAC |
| 26 | Multi-role Management Platform | `PB-SVC-ADM-MULTI` | $1,620.00 · PKR 449,000 | https://playbeat.digital/product/PB-SVC-ADM-MULTI |
| 27 | Business Workflow Automation | `PB-SVC-AUTO-WF` | $720.00 · PKR 199,000 | https://playbeat.digital/product/PB-SVC-AUTO-WF |
| 28 | CRM + Marketing Automation | `PB-SVC-AUTO-CRM` | $1,260.00 · PKR 349,000 | https://playbeat.digital/product/PB-SVC-AUTO-CRM |
| 29 | Enterprise Automation Suite | `PB-SVC-AUTO-ENT` | $1,790.00 · PKR 499,000 | https://playbeat.digital/product/PB-SVC-AUTO-ENT |
| 30 | MVP Web Application | `PB-SVC-CUST-MVP` | $900.00 · PKR 249,000 | https://playbeat.digital/product/PB-SVC-CUST-MVP |
| 31 | SaaS Platform Development | `PB-SVC-CUST-SAAS` | $1,620.00 · PKR 449,000 | https://playbeat.digital/product/PB-SVC-CUST-SAAS |
| 32 | Enterprise Custom Web Application | `PB-SVC-CUST-ENT` | $2,520.00 · PKR 699,000 | https://playbeat.digital/product/PB-SVC-CUST-ENT |

## Digital Products — 120 (curated storefront catalog)

| # | Product | SKU | Price (USD / PKR) | Link |
| --- | --- | --- | --- | --- |
| 1 | The Forest PC Steam Pre Loaded Account | `PB-DIG-101` | $0.89 · PKR 248 | https://playbeat.digital/product/PB-DIG-101 |
| 2 | Sid Meier's Civilization VI PC Steam Preloaded Account | `PB-DIG-102` | $2.99 · PKR 833 | https://playbeat.digital/product/PB-DIG-102 |
| 3 | Sniper Ghost Warrior Contracts 2 PC Steam Pre Loaded Account | `PB-DIG-103` | $3.29 · PKR 916 | https://playbeat.digital/product/PB-DIG-103 |
| 4 | Kingdom Come: Deliverance PC Steam Pre Loaded Account | `PB-DIG-104` | $3.99 · PKR 1,111 | https://playbeat.digital/product/PB-DIG-104 |
| 5 | Suicide Squad: Kill the Justice League PC Steam Preloaded Account | `PB-DIG-105` | $3.99 · PKR 1,111 | https://playbeat.digital/product/PB-DIG-105 |
| 6 | High On Life PC Steam Preloaded Account | `PB-DIG-106` | $6.99 · PKR 1,947 | https://playbeat.digital/product/PB-DIG-106 |
| 7 | Ready or Not PC Steam Preloaded Account | `PB-DIG-107` | $7.59 · PKR 2,114 | https://playbeat.digital/product/PB-DIG-107 |
| 8 | Battlefield 2042 XBOX One ARS | `PB-DIG-108` | $7.85 · PKR 2,186 | https://playbeat.digital/product/PB-DIG-108 |
| 9 | X-Plane 11 PC Steam Preloaded Account | `PB-DIG-109` | $8.59 · PKR 2,392 | https://playbeat.digital/product/PB-DIG-109 |
| 10 | GRID Legends XBOX One / Series X|S ARS | `PB-DIG-110` | $9.39 · PKR 2,615 | https://playbeat.digital/product/PB-DIG-110 |
| 11 | Battlefield 2042 XBOX Series X|S ARS | `PB-DIG-111` | $9.99 · PKR 2,782 | https://playbeat.digital/product/PB-DIG-111 |
| 12 | iTunes SEK 50 SE Card | `PB-DIG-112` | $6.09 · PKR 1,696 | https://playbeat.digital/product/PB-DIG-112 |
| 13 | R$30 PlayStation PSN Card BR | `PB-DIG-113` | $8.14 · PKR 2,267 | https://playbeat.digital/product/PB-DIG-113 |
| 14 | Steam Wallet Code 300 ARS - Argentina Peso | `PB-DIG-114` | $4.26 · PKR 1,186 | https://playbeat.digital/product/PB-DIG-114 |
| 15 | Steam Wallet Code 500 ARS - Argentina Peso | `PB-DIG-115` | $7.10 · PKR 1,977 | https://playbeat.digital/product/PB-DIG-115 |
| 16 | Amazon $1 Gift Card US | `PB-DIG-116` | $1.59 · PKR 443 | https://playbeat.digital/product/PB-DIG-116 |
| 17 | £50 PSN PlayStation Network Card UK | `PB-DIG-117` | $86.94 · PKR 24,213 | https://playbeat.digital/product/PB-DIG-117 |
| 18 | MotoGP 26 EU Nintendo Switch CD Key | `PB-DIG-118` | $38.37 · PKR 10,686 | https://playbeat.digital/product/PB-DIG-118 |
| 19 | Xbox Live 6 Month Gold Subscription (Turkey) | `PB-DIG-119` | $18.99 · PKR 5,289 | https://playbeat.digital/product/PB-DIG-119 |
| 20 | iTunes $2 USD Gift Code | `PB-DIG-120` | $2.49 · PKR 693 | https://playbeat.digital/product/PB-DIG-120 |
| 21 | Xbox Live Gold 12 Month Brazil Region | `PB-DIG-121` | $29.75 · PKR 8,285 | https://playbeat.digital/product/PB-DIG-121 |
| 22 | Playstation Plus 1 (30 day) Month Membership Code (UK) | `PB-DIG-122` | $10.70 · PKR 2,980 | https://playbeat.digital/product/PB-DIG-122 |
| 23 | £12 PlayStation PSN Card UK | `PB-DIG-123` | $29.90 · PKR 8,327 | https://playbeat.digital/product/PB-DIG-123 |
| 24 | Xbox Game Pass Ultimate - 1 Month XBOX One / Series X|S / Windows 10 CD Key (NON-STACKABLE) US | `PB-DIG-124` | $12.12 · PKR 3,375 | https://playbeat.digital/product/PB-DIG-124 |
| 25 | £5 PlayStation PSN Card UK | `PB-DIG-125` | $6.39 · PKR 1,780 | https://playbeat.digital/product/PB-DIG-125 |
| 26 | £40 Xbox Gift Card UK | `PB-DIG-126` | $53.29 · PKR 14,841 | https://playbeat.digital/product/PB-DIG-126 |
| 27 | Amazon SAR10 Gift Card KSA | `PB-DIG-127` | $3.99 · PKR 1,111 | https://playbeat.digital/product/PB-DIG-127 |
| 28 | Google Play Gift Card TL100 Turkey | `PB-DIG-128` | $3.99 · PKR 1,111 | https://playbeat.digital/product/PB-DIG-128 |
| 29 | iTunes $5 USD Gift Code | `PB-DIG-129` | $5.99 · PKR 1,668 | https://playbeat.digital/product/PB-DIG-129 |
| 30 | Call of Duty: Black Ops 6 BETA Access CD Key (PSN/XBOX Only) | `PB-DIG-130` | $9.99 · PKR 2,782 | https://playbeat.digital/product/PB-DIG-130 |
| 31 | MotoGP 26 EU Nintendo Switch 2 CD Key | `PB-DIG-131` | $36.91 · PKR 10,279 | https://playbeat.digital/product/PB-DIG-131 |
| 32 | Amazon CAD$5 Gift Card Canada | `PB-DIG-132` | $5.62 · PKR 1,565 | https://playbeat.digital/product/PB-DIG-132 |
| 33 | Google Play SAR20 KSA | `PB-DIG-133` | $6.99 · PKR 1,947 | https://playbeat.digital/product/PB-DIG-133 |
| 34 | $3 PSN US Card | `PB-DIG-134` | $3.59 · PKR 1,000 | https://playbeat.digital/product/PB-DIG-134 |
| 35 | STEAM GIFT CARD $2 USD US | `PB-DIG-135` | $3.59 · PKR 1,000 | https://playbeat.digital/product/PB-DIG-135 |
| 36 | Steam Gift Card $10 HKD - For USD Currency Accounts | `PB-DIG-136` | $10.51 · PKR 2,927 | https://playbeat.digital/product/PB-DIG-136 |
| 37 | Playstation Plus 12 Month UK Offer | `PB-DIG-137` | $42.99 · PKR 11,973 | https://playbeat.digital/product/PB-DIG-137 |
| 38 | iTunes $10 USD Gift Code | `PB-DIG-138` | $10.99 · PKR 3,061 | https://playbeat.digital/product/PB-DIG-138 |
| 39 | $20 Xbox Gift Card US | `PB-DIG-139` | $19.98 · PKR 5,564 | https://playbeat.digital/product/PB-DIG-139 |
| 40 | Amazon $5 Gift Card US | `PB-DIG-140` | $5.99 · PKR 1,668 | https://playbeat.digital/product/PB-DIG-140 |
| 41 | Amazon £5 Gift Card UK | `PB-DIG-141` | $7.59 · PKR 2,114 | https://playbeat.digital/product/PB-DIG-141 |
| 42 | STEAM GIFT CARD $15 USD US | `PB-DIG-142` | $18.18 · PKR 5,063 | https://playbeat.digital/product/PB-DIG-142 |
| 43 | Xbox Gift Card Poland 20 PL | `PB-DIG-143` | $7.16 · PKR 1,994 | https://playbeat.digital/product/PB-DIG-143 |
| 44 | Amazon CAD$10 Gift Card Canada | `PB-DIG-144` | $9.25 · PKR 2,576 | https://playbeat.digital/product/PB-DIG-144 |
| 45 | Xbox Game Pass Essential - 1 Month IN | `PB-DIG-145` | $9.93 · PKR 2,766 | https://playbeat.digital/product/PB-DIG-145 |
| 46 | Google Play SAR30 KSA | `PB-DIG-146` | $9.99 · PKR 2,782 | https://playbeat.digital/product/PB-DIG-146 |
| 47 | Xbox Game Pass Core 3 Month MX | `PB-DIG-147` | $21.96 · PKR 6,116 | https://playbeat.digital/product/PB-DIG-147 |
| 48 | Xbox Gift Card Poland 70 PL | `PB-DIG-148` | $22.07 · PKR 6,146 | https://playbeat.digital/product/PB-DIG-148 |
| 49 | Steam Gift Card $160 HKD | `PB-DIG-149` | $26.38 · PKR 7,347 | https://playbeat.digital/product/PB-DIG-149 |
| 50 | Xbox €25 EUR Gift Card | `PB-DIG-150` | $35.43 · PKR 9,867 | https://playbeat.digital/product/PB-DIG-150 |
| 51 | Steam Gift Card $30 HKD - For USD Currency Accounts | `PB-DIG-151` | $35.97 · PKR 10,018 | https://playbeat.digital/product/PB-DIG-151 |
| 52 | iTunes $6 US Card | `PB-DIG-152` | $6.99 · PKR 1,947 | https://playbeat.digital/product/PB-DIG-152 |
| 53 | Xbox Game Pass Ultimate - 1 Month XBOX One / Series X|S / PC CD Key (NON-STACKABLE) IN | `PB-DIG-153` | $16.25 · PKR 4,526 | https://playbeat.digital/product/PB-DIG-153 |
| 54 | Steam Wallet Card S$30 SG Activation Code | `PB-DIG-154` | $32.25 · PKR 8,982 | https://playbeat.digital/product/PB-DIG-154 |
| 55 | Steam Gift Card $300 HKD | `PB-DIG-155` | $51.52 · PKR 14,348 | https://playbeat.digital/product/PB-DIG-155 |
| 56 | Roblox Game eCard 4500 Robux US XBOX One Key | `PB-DIG-156` | $54.90 · PKR 15,290 | https://playbeat.digital/product/PB-DIG-156 |
| 57 | Fortnite 1000 V-Bucks Epic Games CD Key | `PB-DIG-157` | $82.42 · PKR 22,954 | https://playbeat.digital/product/PB-DIG-157 |
| 58 | EA SPORTS FC 26 - Pre-Order Bonus DLC EU Nintendo Switch CD Key | `PB-DIG-158` | $2.95 · PKR 822 | https://playbeat.digital/product/PB-DIG-158 |
| 59 | Steam Gift Card ₹99 INR | `PB-DIG-159` | $3.35 · PKR 933 | https://playbeat.digital/product/PB-DIG-159 |
| 60 | Steam Gift Card ₺100 TR | `PB-DIG-160` | $3.87 · PKR 1,078 | https://playbeat.digital/product/PB-DIG-160 |
| 61 | Spotify 3-month Premium EU Trial Pass (ONLY FOR NEW ACCOUNTS) | `PB-DIG-161` | $8.26 · PKR 2,300 | https://playbeat.digital/product/PB-DIG-161 |
| 62 | Xbox Game Pass Core 3 Month AR | `PB-DIG-162` | $11.26 · PKR 3,136 | https://playbeat.digital/product/PB-DIG-162 |
| 63 | $10 Xbox Gift Card US | `PB-DIG-163` | $11.43 · PKR 3,183 | https://playbeat.digital/product/PB-DIG-163 |
| 64 | Steam Gift Card $300 TWD | `PB-DIG-164` | $12.39 · PKR 3,451 | https://playbeat.digital/product/PB-DIG-164 |
| 65 | €10 XBOX LIVE Germany | `PB-DIG-165` | $12.59 · PKR 3,506 | https://playbeat.digital/product/PB-DIG-165 |
| 66 | $10 Google Play Gift Card US | `PB-DIG-166` | $12.64 · PKR 3,520 | https://playbeat.digital/product/PB-DIG-166 |
| 67 | Xbox Game Pass Ultimate - 14 days Trial (Only New Accounts) US | `PB-DIG-167` | $15.32 · PKR 4,267 | https://playbeat.digital/product/PB-DIG-167 |
| 68 | Xbox Game Pass Ultimate - 14 Day Trial (Only New Accounts) | `PB-DIG-168` | $17.83 · PKR 4,966 | https://playbeat.digital/product/PB-DIG-168 |
| 69 | Xbox Game Pass Ultimate 1 Month EU | `PB-DIG-169` | $19.08 · PKR 5,314 | https://playbeat.digital/product/PB-DIG-169 |
| 70 | Nintendo eShop $20 Gift Cards US | `PB-DIG-170` | $19.69 · PKR 5,484 | https://playbeat.digital/product/PB-DIG-170 |
| 71 | Xbox Game Pass Core 3 Month | `PB-DIG-171` | $26.34 · PKR 7,336 | https://playbeat.digital/product/PB-DIG-171 |
| 72 | Nintendo eShop Prepaid Card €25 EU Key | `PB-DIG-172` | $30.06 · PKR 8,372 | https://playbeat.digital/product/PB-DIG-172 |
| 73 | Amazon £20 UK | `PB-DIG-173` | $36.11 · PKR 10,057 | https://playbeat.digital/product/PB-DIG-173 |
| 74 | STEAM GIFT CARD $25 USD US | `PB-DIG-174` | $36.24 · PKR 10,093 | https://playbeat.digital/product/PB-DIG-174 |
| 75 | STEAM GIFT CARD $30 USD US | `PB-DIG-175` | $40.95 · PKR 11,405 | https://playbeat.digital/product/PB-DIG-175 |
| 76 | Xbox €45 EUR Gift Card | `PB-DIG-176` | $64.91 · PKR 18,077 | https://playbeat.digital/product/PB-DIG-176 |
| 77 | Xbox Game Pass Ultimate - 3 Months FR XBOX One / Series X|S / PC CD Key | `PB-DIG-177` | $65.34 · PKR 18,197 | https://playbeat.digital/product/PB-DIG-177 |
| 78 | Xbox Game Pass Essential - 12 Month (EU) | `PB-DIG-178` | $70.55 · PKR 19,648 | https://playbeat.digital/product/PB-DIG-178 |
| 79 | Xbox Game Pass Essential - 12 Month FR | `PB-DIG-179` | $74.52 · PKR 20,754 | https://playbeat.digital/product/PB-DIG-179 |
| 80 | Roblox Game eCard $50 XBOX One / Xbox Series X|S CD Key | `PB-DIG-180` | $280.90 · PKR 78,231 | https://playbeat.digital/product/PB-DIG-180 |
| 81 | $1 PSN US Card | `PB-DIG-181` | $1.59 · PKR 443 | https://playbeat.digital/product/PB-DIG-181 |
| 82 | Steam Gift Card 500 ARS AR | `PB-DIG-182` | $3.15 · PKR 877 | https://playbeat.digital/product/PB-DIG-182 |
| 83 | Steam Gift Card $40 HKD | `PB-DIG-183` | $6.44 · PKR 1,794 | https://playbeat.digital/product/PB-DIG-183 |
| 84 | Nintendo eShop $5 Gift Cards | `PB-DIG-184` | $7.03 · PKR 1,958 | https://playbeat.digital/product/PB-DIG-184 |
| 85 | Amazon SAR25 Gift Card KSA | `PB-DIG-185` | $7.99 · PKR 2,225 | https://playbeat.digital/product/PB-DIG-185 |
| 86 | Xbox Gift Card Brazil 50 BR | `PB-DIG-186` | $11.14 · PKR 3,102 | https://playbeat.digital/product/PB-DIG-186 |
| 87 | Amazon $10 Gift Card US | `PB-DIG-187` | $11.99 · PKR 3,339 | https://playbeat.digital/product/PB-DIG-187 |
| 88 | 3 Month Xbox Live Gold Membership (VPN Activation) | `PB-DIG-188` | $14.68 · PKR 4,088 | https://playbeat.digital/product/PB-DIG-188 |
| 89 | 3 Month Xbox Live Gold Membership Offer | `PB-DIG-189` | $15.99 · PKR 4,453 | https://playbeat.digital/product/PB-DIG-189 |
| 90 | Google Play SAR50 KSA | `PB-DIG-190` | $15.99 · PKR 4,453 | https://playbeat.digital/product/PB-DIG-190 |
| 91 | iTunes $15 USD Gift Code | `PB-DIG-191` | $15.99 · PKR 4,453 | https://playbeat.digital/product/PB-DIG-191 |
| 92 | Xbox Game Pass Ultimate - 1 Month XBOX One / Series X|S / Windows 10 CD Key (NON-STACKABLE) EU | `PB-DIG-192` | $16.09 · PKR 4,481 | https://playbeat.digital/product/PB-DIG-192 |
| 93 | Xbox Game Pass Essential - 3 Month EU | `PB-DIG-193` | $17.04 · PKR 4,746 | https://playbeat.digital/product/PB-DIG-193 |
| 94 | £15 Xbox Gift Card UK | `PB-DIG-194` | $21.12 · PKR 5,882 | https://playbeat.digital/product/PB-DIG-194 |
| 95 | £25 Xbox Gift Card UK | `PB-DIG-195` | $40.98 · PKR 11,413 | https://playbeat.digital/product/PB-DIG-195 |
| 96 | £35 PlayStation PSN Card UK | `PB-DIG-196` | $46.56 · PKR 12,967 | https://playbeat.digital/product/PB-DIG-196 |
| 97 | Xbox Game Pass Ultimate - 3 Month USA | `PB-DIG-197` | $55.81 · PKR 15,543 | https://playbeat.digital/product/PB-DIG-197 |
| 98 | XBOX Live 12 Month Gold Subscription Card US | `PB-DIG-198` | $55.99 · PKR 15,593 | https://playbeat.digital/product/PB-DIG-198 |
| 99 | Google Play Gift Card TL50 Turkey | `PB-DIG-199` | $1.32 · PKR 368 | https://playbeat.digital/product/PB-DIG-199 |
| 100 | Steam Gift Card ฿75 THB | `PB-DIG-200` | $3.98 · PKR 1,108 | https://playbeat.digital/product/PB-DIG-200 |
| 101 | Steam Gift Card $150 TWD | `PB-DIG-201` | $7.06 · PKR 1,966 | https://playbeat.digital/product/PB-DIG-201 |
| 102 | Spotify 3-month Premium Trial Pass (ONLY FOR NEW ACCOUNTS) | `PB-DIG-202` | $7.66 · PKR 2,133 | https://playbeat.digital/product/PB-DIG-202 |
| 103 | iTunes $9 US Card | `PB-DIG-203` | $9.59 · PKR 2,671 | https://playbeat.digital/product/PB-DIG-203 |
| 104 | Xbox Game Pass Essential - 3 Month BR | `PB-DIG-204` | $11.26 · PKR 3,136 | https://playbeat.digital/product/PB-DIG-204 |
| 105 | XBOX Game Pass Essential - 3 Month Subscription Card AU | `PB-DIG-205` | $11.60 · PKR 3,231 | https://playbeat.digital/product/PB-DIG-205 |
| 106 | XBOX Game Pass Core 1 Month Subscription Card MX | `PB-DIG-206` | $13.20 · PKR 3,676 | https://playbeat.digital/product/PB-DIG-206 |
| 107 | £10 Xbox Gift Card UK | `PB-DIG-207` | $13.83 · PKR 3,852 | https://playbeat.digital/product/PB-DIG-207 |
| 108 | Amazon $15 Gift Card US | `PB-DIG-208` | $16.29 · PKR 4,537 | https://playbeat.digital/product/PB-DIG-208 |
| 109 | Pokemon Pokopia - Pre-order Bonus DLC EU Nintendo Switch 2 CD Key | `PB-DIG-209` | $19.27 · PKR 5,367 | https://playbeat.digital/product/PB-DIG-209 |
| 110 | Mario Kart 8 Deluxe Booster Pack DLC Nintendo Switch EU | `PB-DIG-210` | $30.86 · PKR 8,595 | https://playbeat.digital/product/PB-DIG-210 |
| 111 | XBOX Game Pass Essential - 6 Month Subscription Card CA | `PB-DIG-211` | $46.96 · PKR 13,078 | https://playbeat.digital/product/PB-DIG-211 |
| 112 | Roblox Game eCard 4500 Robux NA XBOX One Key | `PB-DIG-212` | $54.90 · PKR 15,290 | https://playbeat.digital/product/PB-DIG-212 |
| 113 | Xbox Game Pass Ultimate - 1 Month Trial (Only New Accounts) | `PB-DIG-213` | $67.42 · PKR 18,776 | https://playbeat.digital/product/PB-DIG-213 |
| 114 | iTunes UAE 250 AED Gift Card | `PB-DIG-214` | $76.24 · PKR 21,233 | https://playbeat.digital/product/PB-DIG-214 |
| 115 | Steam Gift Card $60 - For USD Currency Accounts | `PB-DIG-215` | $79.57 · PKR 22,160 | https://playbeat.digital/product/PB-DIG-215 |
| 116 | Steam Gift Card $500 HKD | `PB-DIG-216` | $83.91 · PKR 23,369 | https://playbeat.digital/product/PB-DIG-216 |
| 117 | Xbox Game Pass Essential - 12 Month CA | `PB-DIG-217` | $90.75 · PKR 25,274 | https://playbeat.digital/product/PB-DIG-217 |
| 118 | Google Play Gift Card AED30 UAE | `PB-DIG-218` | $8.99 · PKR 2,504 | https://playbeat.digital/product/PB-DIG-218 |
| 119 | Google Play Gift Card €10 DE | `PB-DIG-219` | $11.49 · PKR 3,200 | https://playbeat.digital/product/PB-DIG-219 |
| 120 | PS Plus Essential 1 Month (US) | `PB-DIG-220` | $12.29 · PKR 3,423 | https://playbeat.digital/product/PB-DIG-220 |

## LIVE TV Plans — 3

| # | Product | SKU | Price (USD / PKR) | Link |
| --- | --- | --- | --- | --- |
| 1 | Playbeat TV Premium — 1 Month Xtream Line | `PB-TV-XTREAM-1M` | $6.99 · PKR 1,947 | https://playbeat.digital/product/PB-TV-XTREAM-1M |
| 2 | Playbeat TV ActiveCode — 3 Month Pass | `PB-TV-ACTIVE-3M` | $17.99 · PKR 5,010 | https://playbeat.digital/product/PB-TV-ACTIVE-3M |
| 3 | Playbeat TV Ultimate 4K — 12 Month Family Pass | `PB-TV-ANNUAL-12M` | $49.99 · PKR 13,922 | https://playbeat.digital/product/PB-TV-ANNUAL-12M |

## Notes

- Prices are catalog list prices; B2B discounts obey the playbook caps (Basic ≤10%,
  Professional ≤12%, Enterprise ≤15%, never below SKU floor) and stay subject to owner approval.
- This file is generated from the live catalog; if the catalog changes, regenerate before sharing.
