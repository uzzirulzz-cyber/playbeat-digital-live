# ADMIN 3.0 CONSOLE — DEPLOYED & CONNECTED TO STOREFRONT

**Date:** 2026-11-26 · **Source:** `github.com/uzzirulzz-cyber/admin3.0` (branch `main`, commit `59d1945`)
**Status:** LIVE at https://admin.playbeat.digital and https://manage.playbeat.digital
**Worker version:** `playbeat-admin` `c74494a0-fd7c-4dc4-83c7-2334946449b8`

## What "connect each other" meant and how it is applied

The repo already contained the full relation design; it was built and deployed so both sides now
share one brain:

1. **Shared Cloudflare KV** — `PLAYBEAT_KV` namespace `bcc870e4a4…` bound to BOTH workers:
   - `pb:catalog:v1` — the admin Catalog page edits the exact catalog the storefront serves
     (verified: admin reads 6,523 items; storefront `/api/storefront/catalog` serves 120 published)
   - `pb:orders:v1` — Order Fulfillment page shows live storefront orders (3 orders, $21.54 30-day
     verified revenue, all fulfilled)
   - `pb:auth:u:*` — Customers page lists real storefront account sessions
   - `pb:adsense:config:v1`, `pb:meta:config:v1`, `pb:tiktok:config:v1` — integrations configs shared
   - `pb:crm:leads:v1` — CRM pipeline (admin-side module, ready for storefront lead capture)
2. **Service binding** `STOREFRONT` → `playbeat-digital` (worker-to-worker, zero latency):
   - `GET /api/admin/storefront/status` → `serviceBindingActive: true`, health probe OK
   - Admin login Strategy C verifies passwords against the storefront worker's `/api/admin/login`
     (one password for both systems), and adopts the storefront-issued admin token
   - Real AdSense Management API v2 proxying through the storefront's OAuth config
3. **Custom domains** — `admin.playbeat.digital` + `manage.playbeat.digital` now serve the new
   Argon console (replacing the old static "spike" stub). Storefront `/admin` still 302s to
   `admin.playbeat.digital`, so the storefront keeps zero admin UI.

## Verification performed (live)

| Check | Result |
| --- | --- |
| Console assets | new build served (`index-pOAA-6qB.js`), title "PlayBeat Admin Console" |
| `GET /api/admin/auth-status` | `mode: "env"`, `upstreamConfigured: true` |
| `POST /api/admin/login` (shared password) | ok, role admin, token issued |
| `GET /api/admin/catalog` | 6,523 products from shared KV |
| `GET /api/admin/orders` | real storefront orders (PAID_FULFILLED) |
| `GET /api/admin/summary` | revenue 30d $21.54 / Rs 5,998 · 3 orders · catalog 6,5xx |
| `GET /api/admin/customers` | real storefront accounts |
| `GET /api/admin/storefront/status` | service binding active, storefront health OK |
| Storefront after deploy | `/` 200 (new homepage) · `/store` 200 · `/admin` 302 → admin subdomain · catalog API OK |
| `ads.txt` | `google.com, pub-9777611286139666, DIRECT, …` — matches console `ADSENSE_ACCOUNT` |

## Secrets / config set

- `ADMIN_PASSWORD` secret set on `playbeat-admin` (same password as the storefront admin login)
- Meta/TikTok/AdSense tokens continue to be read from the shared KV configs
  (`pb:meta:token:v1` etc.) — no duplicate secrets needed

## Console modules now live

Overview KPIs · AdSense analytics (5 domains) · Storefront Catalog + TV channels/plans manager ·
Order Fulfillment · WhatsApp/Meta CRM pipeline · Customer accounts & reset codes · Channel
Integrations (Google AdSense/Ads/GA4, Facebook/Instagram/Threads, TikTok) · Electronic First
Affiliate API (`ywzhmdg`) · Profile customization studio.

## Follow-ups (not blocking)

- The React bundle is ~977 KB minified (chunk-size warning only) — code-split later if load feel matters.
- If the old `admin.playbeat.digital` zone routes on `playbeat-admin` linger in the dashboard,
  they point to the same worker — harmless; clean up at will.
