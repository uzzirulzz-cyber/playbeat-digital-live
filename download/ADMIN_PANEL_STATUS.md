# PlayBeat Admin Console — admin.playbeat.digital

Date: 2026-11-24 (v2). Stack: **the real Tailwind-Admin free Next.js template** (github.com/Tailwind-Admin/free-tailwind-admin-dashboard-template, `tailwind-admin-nextjs-free/package`) + PlayBeat functional pages, **Next.js 16 + React 19 + Tailwind 4 + ApexCharts + tailwind-sidebar**, exported statically and served by the Cloudflare Worker `playbeat-admin` at **https://admin.playbeat.digital**.

v1 (hand-rolled shadcn imitation) was replaced on the same day: the actual template repo was cloned to `reference/tw-admin-template`, copied to `admin-next/`, pruned to the PlayBeat scope and wired to the live admin APIs. All PlayBeat functionality from v1 is preserved.

---

## 1. How the template was applied

| Layer | Source |
|---|---|
| Theme, fonts (DM Sans), light/dark system | template `globals.css` + ThemeProvider — untouched |
| Layout: Sidebar + Header + breadcrumbs | template `(DashboardLayout)` route group — untouched structure |
| UI kit | template `src/components/ui/*` (button, card, table, tabs, dialog, select, sheet, avatar…) |
| Dashboard widgets | template components `ProfileWelcome / TopCards / SalesOverview / YearlyBreakup / MonthlyEarning / RecentTransaction / ProductPerformance / Footer`, rewritten to consume live PlayBeat data (props instead of demo arrays) |
| Charts | react-apexcharts (template's chart lib) — revenue bar chart, status donut, month sparkline |
| Icons | @iconify solar/tabler sets (template pattern) |
| Login | template CardBox card + PlayBeat password + Firebase passwordless bridge |
| Functional pages | orders / catalog / inquiries / integrations ported 1:1 from v1 (same API calls, same actions), restyled with template tokens |
| Branding | FullLogo → PlayBeat wordmark, manifest/favicon, page titles, header title, sidebar promo → storefront link |

Removed from the template: demo apps (blog/notes/tickets), sample page, icons/utilities galleries, API route handlers, service worker + PWA registration, Vercel deploy button, demo Search/Notifications widgets. Login URL moved from the template's `/auth/login` to `/login` (worker/API redirect compatibility).

## 2. What the panel does (verified live)

| Section | Capabilities |
|---|---|
| **Login** | password → HMAC session token (`pb_admin_token_v2`), rate-limit aware, auto-401 handling, show/hide password, Firebase Google passwordless (allow-list bridge via playbeat.digital) |
| **Dashboard** | welcome banner with catalog snapshot, 7 KPI cards (swiper), 30-day revenue bar chart, order-status donut, this-month revenue sparkline, recent orders timeline, integration status card (AdSense / Meta / TikTok / PayPal / Rapid / ElectronicFirst), catalog-by-category table, USD→PKR + sync footnote |
| **Orders** | list, verify & fulfill (issues keys), delete, create manual order (multi-SKU, channel, ref, USD/PKR) |
| **Catalog** | Products (search + pagination + CSV export + delete + add/update), Services, TV Channels, TV Plans, ElectronicFirst sync |
| **Inquiries** | CRM lead list, status workflow (NEW/CONTACTED/WON/LOST), one-click re-send to Meta CAPI / TikTok Events API |
| **Integrations** | Meta (token, app credentials, WABA/dataset, FB inbox), TikTok (pixel + token + test event), AdSense (publisher/ads.txt, analytics, OAuth + manual refresh-token, disconnect), Firebase admin allow-list |
| **Shell** | dark/light toggle (no hydration errors), mobile drawer sidebar, profile dropdown with sign-out |

## 3. Verified end-to-end (headless Chromium, live, 2026-11-24)

- Login: wrong password → "Incorrect admin password."; correct password → dashboard with real data (6,523 products / 846 deals / 32 services / 16 channels + 3 plans / 4 leads / $21.54 30-day order value / 3 orders).
- Orders: 3 live orders with PAID_FULFILLED badges, item chips, issued-key counts.
- Catalog: product table with prices, discounts, stock, live badges, tabs.
- Inquiries: 4 leads with status badges + resend buttons.
- Integrations: honest state — Meta token expired banner, TikTok not linked, AdSense SA connected, Firebase allow-list editable.
- Dark mode + mobile (390px) layouts verified; sign-out returns to /login; no React hydration errors.
- Storefront regression: playbeat.digital/admin → 302 → admin.playbeat.digital; storefront HTML contains no admin links; admin subdomain `/admin` → 302 → panel root.

## 4. Files & deploy

- Template source (pristine clone): `reference/tw-admin-template/`
- Working app: `admin-next/` (`src/app/(DashboardLayout)/{page,orders,catalog,inquiries,integrations}`, `src/app/login`, `src/app/components/dashboard/*`, `src/components/admin/{shell,ui}.tsx`, `src/lib/admin-api.ts`)
- Worker: `pbwork/admin-worker/{worker.js,wrangler.jsonc,site/}` (service binding `MAIN` → playbeat-digital; static export in `site/`)
- Deploy: `cd admin-next && npx next build && rm -rf pbwork/admin-worker/site && cp -r out pbwork/admin-worker/site && cd pbwork/admin-worker && CLOUDFLARE_API_TOKEN=$(cat scripts/cf_token.txt) npx wrangler deploy`
- Static-export config: `output: 'export'`, `trailingSlash: true`, images unoptimized; login page wrapped in Suspense (useSearchParams).

## 5. Notes

- Same admin password as before; same `pb_admin_token_v2` sessions — the swap was UI-only, no API/token changes.
- Dashboard shows live integration reality: Meta token expired (paste fresh token in Integrations → Meta), TikTok Events API not linked, PayPal/Rapid manual rail, ElectronicFirst snapshot mode.
- Worker still sets `X-Robots-Tag: noindex, nofollow` on every panel response.
- The template's "Design and Developed by tailwind-admin.com" footer credit is kept (free-template attribution).
