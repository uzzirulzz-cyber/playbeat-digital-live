# PlayBeat — Marketing Pixels & Analytics Integration Status

**Date:** 2026-11-24 · **Deployments:** `playbeat-digital` v46532d12 · `playbeat-admin` vf1f3d30c

---

## 1. What was delivered

### 1.1 Browser pixels embedded on the storefront (main worker)

The worker now injects a "Playbeat marketing pixels" block into the `<head>` of every
HTML page served from the storefront assets (all 5+ domains, SPA routes included):

| Pixel | Status | ID source |
|---|---|---|
| **AdSense** (`adsbygoogle.js`, `ca-pub-9777611286139666`) | **Live** (already in shell) + `ads.txt` live | panel KV `pb:adsense:config:v1` |
| **Meta Pixel** (`fbevents.js` + `fbq('init', …)` + PageView) | **Live** — verified `fbq('init','2326310381542786')` in production HTML | Meta config `datasetId` → fallback Meta App ID `2326310381542786` |
| **TikTok Pixel** (`ttq.load(…)` + page) | **Wired & auto-embeds** the moment a pixel code is saved | KV `pb:tiktok:config:v1.pixelId` (Integrations → TikTok card) |

Pixel IDs are read from KV with a 60-second in-isolate cache, so **saving a pixel in the
admin panel embeds it on the storefront within a minute — no redeploy needed**.

### 1.2 Server-side event delivery (already in place, using the provided tokens)

- **Meta Conversions API** — lead events POST to `graph.facebook.com/v23.0/{datasetId}/events`
  with the stored access token (KV `pb:meta:token:v1` / `META_ACCESS_TOKEN` secret), dataset +
  test-event code from the Integrations panel.
- **TikTok Events API** — lead events POST to `business-api.tiktok.com/open_api/v1.3/event/track/`
  with the saved Events API token; app credentials `sbawn…pnmcj` / secret registered as
  `TIKTOK_CLIENT_KEY` / `TIKTOK_CLIENT_SECRET` worker secrets.
- **AdSense** — OAuth connect (refresh token) or service-account path, publisher
  `ca-pub-9777611286139666`, `/ads.txt` served by the worker.

### 1.3 New in the admin console (admin.playbeat.digital)

- **`/analytics` page** (new sidebar item *Analytics*) in the Tailwind-Admin layout, with
  AdminLTE-style colored KPI boxes and ApexCharts:
  - **AdSense revenue analytics** — earnings / page-views / impressions / clicks KPI boxes,
    daily-earnings area chart, earnings-by-platform donut, top-countries bar chart, top ad units.
    Range selector: today / yesterday / 7 / 28 / MTD.
  - **Meta (Facebook) Page analytics** — followers / page views / engaged users KPI boxes and a
    daily line chart, powered by a new **`GET /api/admin/meta/analytics`** endpoint
    (Page insights via the Page session token, with v18+ ↔ legacy metric-name fallbacks).
  - **TikTok Events API** — status card (app key, pixel code, embed state).
- Existing `/api/admin/adsense/analytics` endpoint now feeds real charts instead of raw JSON.
- Hydration warning `React #418` on these pages is pre-existing template behavior (dashboard
  shows the same); pages render and function correctly.

## 2. Verified live (2026-11-24)

| Check | Result |
|---|---|
| Storefront HTML contains `fbq('init','2326310381542786')` + `fbevents.js` | PASS |
| Storefront HTML contains AdSense `pagead2` script | PASS |
| `ads.txt` returns `google.com, pub-9777611286139666, DIRECT, f08c47fec0942fa0` | PASS |
| `admin.playbeat.digital/analytics/` renders (HTTP 200, full page screenshot taken) | PASS |
| `POST /api/admin/login` → Bearer → `/api/admin/meta/analytics`, `/api/admin/adsense/analytics`, `/api/admin/tiktok/status` | PASS (graceful banners) |
| Storefront `/admin` → 302 `https://admin.playbeat.digital/` (admin only on subdomain) | PASS |
| Storefront bundle has zero admin nav/footer links | PASS |
| E2E account/checkout suite | **22/22 PASS** |

## 3. Action needed on your side (3 clicks)

1. **Meta token expired today.** Generate a fresh token (Graph API Explorer or Business
   Settings → System Users) with `pages_show_list`, `pages_read_engagement`,
   `pages_manage_metadata`, `pages_messaging` (+ `instagram_basic` if needed) and paste it in
   **Integrations → Meta Platform → Access token**. The Page analytics cards and CAPI light up
   immediately after.
2. **Enable the AdSense Management API on project `18573703566`** — one click:
   <https://console.developers.google.com/apis/api/adsense.googleapis.com/overview?project=18573703566>
   (the service account itself is not allowed to enable APIs — verified PERMISSION_DENIED).
   Then *Refresh* on the AdSense card fills the charts. Alternatively use
   **Connect with Google** (OAuth refresh-token path) on the same card.
3. **Paste the TikTok pixel code + Events API access token** in **Integrations → TikTok**.
   The browser pixel then auto-embeds on all storefront pages within ~60 s and server-side
   lead events start flowing. (No TikTok pixel code was included in the provided credentials —
   only the app key/secret — so this is the one piece that must come from your Events Manager.)

## 4. Where things live

- Main worker: `pbwork/worker.final.js` (pixel injection helpers `marketingPixelsFor`,
  `marketingPixelsHeadHtml`; endpoint `/api/admin/meta/analytics`)
- Admin console source: `admin-next/` (page `src/app/(DashboardLayout)/analytics/page.tsx`,
  sidebar `…/layout/sidebar/sidebaritems.ts`), static export synced to `pbwork/admin-worker/site/`
- Screenshot: `scripts/shot-analytics.png`
- Reference template: `reference/tw-admin-template/` (Tailwind-Admin free dashboard)
