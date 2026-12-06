# PlayBeat Digital — Checkout LIVE + Material Kit Admin + Google API
**Date:** 2026-12-06 · **Scope:** playbeat.digital + playbeat.digital/admin ONLY (playbeat.live untouched — no changes deployed there; all work owner-scoped to playbeat.digital)

## 1. Admin dashboard — Material Kit React theme applied (playbeat.digital/admin)
- Applied **Creative Tim Material Kit 2 React** (owner link: github.com/creativetimofficial/material-kit-react)
  as the new default dashboard theme, exactly faithful to the kit's design tokens:
  - Canvas `#f0f2f5` · white cards radius **16px** (borderRadius.xl) · shadow md
    (`0 4px 6px -1px rgba(0,0,0,.1), 0 2px 4px -1px rgba(0,0,0,.06)`)
  - Primary **pink #e91e63** with the MK2 button gradient `195deg #EC407A → #D81B60`
    + colored shadow (`0 4px 20px 0 rgba(0,0,0,.14), 0 7px 10px -5px rgba(233,30,99,.4)`)
  - Info `#1A73E8` · success `#4CAF50` · warning `#FB8C00` · error `#F44335` ·
    secondary text `#7b809a` · headings `#344767` · borders grey[300] `#dee2e6`
  - Type **Roboto** + **Roboto Slab** (headings) — the MK2 faces
  - Sidebar: white rail with pink-gradient active pill; tables: grey[100] header band
- Files: `admin-next/src/admin/themes-material-kit.css` (new preset, scoped
  `[data-pb-theme="material-kit"]`), `AdminThemeKit.tsx` (preset registered as
  **applied default**; storage key bumped `pb-admin-theme-v3`, v2 not migrated —
  same retire-the-previous-default pattern), `layout.tsx` (CSS import + theme-color `#f0f2f5`).
- Theme Studio picker keeps all four presets switchable (Material Kit / PlayBeat
  Dashboard / PlayBeat Premium / Default).
- Deployed: `playbeat-admin` version **7eb41385-6e0d-4697-bc18-68a25a59e063**.
- Verified live: `/` renders `data-pb-theme="material-kit"`, Roboto family, 16px
  cards, pink gradient primary button + active nav pill, canvas `rgb(240,242,245)`
  (headless DOM checks + screenshot `download/panel-screenshots/shot-admin-material-kit.png`).

## 2. AdSense analytics embedded in the dashboard
- New **"AdSense analytics"** card on the dashboard home (`AdSenseAnalyticsCard.tsx`):
  range picker (Today / Yesterday / 7d / 28d / MTD), KPIs — Est. earnings, Page
  views, Ad impressions, Ad clicks (RPM · CTR · currency · days-in-range), live
  from `/api/admin/adsense/analytics` (Google AdSense Management API v2; verified
  numbers only, zero local estimates). Full page remains at `/analytics/`.
- **Reconnected the Google API to the owner's NEW Google Cloud project:** the old
  AdSense OAuth client (project `129116469139-…`) is **deleted at Google** — the
  analytics API returned `Project #18573703566 has been deleted`, so the old
  connect could never work. The newly attached client (project
  `eternal-concept-516821-r3`) is now set on the worker secrets
  `GOOGLE_ADSENSE_CLIENT_ID` / `GOOGLE_ADSENSE_CLIENT_SECRET`; `POST
  /api/admin/adsense/oauth/start` now issues the consent URL with the new client.
- **Owner action to finish connecting (30 seconds, Google Cloud Console):**
  1. Console → `eternal-concept-516821-r3` → APIs & Services → enable **AdSense Management API**.
  2. Credentials → the OAuth client (756318573476-…) → Authorized redirect URIs → add
     `https://playbeat.digital/oauth2callback`
  3. Admin → Integrations → AdSense → **Connect with Google** (or paste a refresh token
     in the manual connect box). Analytics then render in the dashboard card.

## 3. Checkout — LIVE, sign-up gated, PayPal demo removed (owner instruction)
- **Rapid Gateway is the DEFAULT rail in LIVE mode** (`/api/config`:
  `defaultRail: "rapid"`, `rapid.environment: "LIVE"`, merchant #1367;
  storefront checkout opens on the Rapid tab, "PKR · Default").
- **PayPal demo/testing removed:**
  - `/api/paypal/*` → **410 PAYPAL_REMOVED** (server) + client-side block.
  - Checkout TEST/LIVE toggle, TEST_SCENARIO override + Magic Amount sandbox
    fields and the "Trigger Signed Webhook" simulate button removed from the UI;
    `/api/rapid/test-auth` + `/api/rapid/simulate-webhook` → **410 RAPID_TEST_REMOVED**.
  - PayPal tab hidden (checkout shows **Rapid + Manual** only); cart button and
    meta descriptions no longer mention PayPal.
- **REAL Rapid Gateway LIVE integration** (docs.rapidgateway.pk pattern):
  `POST /v1/payments` at `https://secure.rapid-gateway.com` with Bearer key +
  Idempotency-Key, PKR amount, methods easypaisa/jazzcash/card/bank/raast,
  return_url `/account`, webhook `/api/webhooks/rapid` (X-RG-Signature
  HMAC-SHA256 verified); status polling via `GET /v1/payments/{id}`;
  success → keys auto-dispatched (`PAID_FULFILLED`).
  **Owner action to activate live PKR payments:** add worker secret
  `RAPID_SECRET_KEY` (merchant portal → API keys; optional
  `RAPID_WEBHOOK_SECRET` for webhooks). Until then the checkout honestly reports
  "live API key not configured" on the Rapid tab and the Manual rail takes orders.
- **Customers must sign up to checkout** (enforced BOTH sides):
  - Server: `/api/rapid/create-session` + `/api/orders/manual` require a valid
    customer session (pb_auth cookie or Firebase Bearer idToken); admins keep
    their session for manual orders. Unauthenticated → 401 SIGNIN_REQUIRED.
  - UI: checkout modal is gated by a "Sign in to checkout" overlay with
    **Continue with Google** (Firebase popup, in-modal — cart preserved) and
    email/SMS fallback to `/login`. After sign-in the customer returns to a
    ready checkout; order email/uid are stamped from the VERIFIED account.
  - Auth API (all features, all at playbeat.digital): `POST /api/auth/verify`,
    `GET /api/auth/me`, `POST /api/auth/logout`, `/api/account/profile`,
    admin Google passwordless login (Firebase bridge + KV allowlist
    `pb:admin:allowlist:v1` via Integrations → Admin access).
- Deployed: `playbeat-digital` versions `c1a0ff7f → 8e451ad7 → 99c145c7 → 13eb98d0`
  (worker + patched storefront bundle; assets cleaned of .bak files).
- Verified live (headless): gate overlay on checkout open, visible tabs =
  Rapid + Manual only, checkout button "Checkout · Rapid PKR / Manual",
  401s on unauthenticated order APIs, 410s on PayPal/test endpoints,
  `/login` shows Google/GitHub/Facebook/Phone/Email.
  Screenshots: `download/panel-screenshots/shot-storefront-gate.png`,
  `shot-login-page.png`.

## 4. Functional order path TODAY (no fabrication)
1. Customer signs up (Google — 30 s) → cart → checkout (Rapid default; Manual tab:
   Easypaisa · JazzCash · Bank/IBAN · **USDT TRC-20** with on-chain verification
   `/api/payments/usdt/verify`, ≥15 confirmations, exact invoice amount).
2. Payment verified → admin approves/verifies → keys dispatched + order `PAID_FULFILLED`.
3. Revenue truth unchanged: **$0.00 verified until a real invoice-matching USDT
   payment lands** (or a Rapid Gateway LIVE payment confirms); owner deposits never count.

## 5. Files / backups
- Worker: `pbwork/worker.final.js` (backup `worker.final.js.bak-1206b`), deploy via `pbwork/wrangler.jsonc`.
- Storefront: `pbwork/dist/index.html` + `assets/index-CB80RdSZ.js` (backup
  `dist/assets/index-CB80RdSZ.js.bak-1206b` — restored after deploy; no .baks deployed).
- Admin source: `admin-next/` (build `npm run build` → `out/` → `pbwork/admin-worker/site`;
  previous bundle kept at `pbwork/admin-worker/site-backup-1206b`).
- Patch scripts: `scripts/worker_upgrade_1206.py`, `scripts/bundle_patch_1206.py`,
  `scripts/checkout_gate_1206.js` (gate asset served by the worker at `/api/checkout-gate.js`).

## 6. Not touched
- **playbeat.live: zero changes** (read-only lookups only — the owner's explicit
  boundary). No workers, routes, DNS or content deployed there.
- AdSense pub-8299018145418498 embed trio + ads.txt: unchanged and verified intact.
