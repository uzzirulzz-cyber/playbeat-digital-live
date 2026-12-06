# Playbeat Digital → Google Shopping (Merchant Center) — Status & Runbook

Updated: 2026-11-28 · Site: https://playbeat.digital · Worker: `playbeat-digital` (version `44ed991f`)

---

## TL;DR — current state

| Piece | State |
|---|---|
| Full catalog (6,520 sellable products) in KV `pb:catalog:v1` | ✅ source of truth |
| Storefront full-catalog index `https://playbeat.digital/data/storefront-index.json` | ✅ **live today** (was broken SPA HTML before) |
| USD feed `https://playbeat.digital/data/google-shopping-feed-usd.xml` | ✅ **live today** — 6,520 items, validated |
| PKR feed `https://playbeat.digital/data/google-shopping-feed-pkr.xml` | ✅ **live today** — 6,520 items, validated |
| `/product/<code>` deep links resolve for every item | ✅ verified in headless Chromium |
| Content API for Shopping enabled on Google project `695434890624` | ✅ enabled programmatically today |
| API push script (batch upsert, diff-based) `scripts/google_shopping_push.py` | ✅ ready, dry-run verified |
| Merchant Center access for the service account | ⛔ **the only missing piece — 2-minute owner step (below)** |

**Nothing is fabricated:** every product, price, image and link comes from the live
KV catalog that powers playbeat.digital. Sales/listings counts shown by Google will
be Google's own.

---

## What was wrong before today (and is fixed)

1. The runbook promised the feeds at `playbeat.digital/data/*.xml`, but the live
   worker served the SPA HTML there (8.5 KB fallback) — Merchant Center would have
   ingested HTML, not products.
2. The storefront only rendered the first 120 products and its
   `/data/storefront-index.json` fetch (6.36 MB, full 6,520-item list) also hit the
   HTML fallback — deep links from any Google listing beyond the first 120 would
   not resolve.
3. No OAuth token had ever been captured (`gshopping_progress.json` was still
   `{"done": []}`), and the old push script relied on the long-dead
   `urn:ietf:wg:oauth:2.0:oob` flow.

Fixes shipped today (worker version `44ed991f`):

- `data/storefront-index.json` + both feed XMLs uploaded as worker assets and now
  served with correct content types (`application/json`, `application/xml`).
- Catalog rebuilt straight from KV (`pb:catalog:v1`, sync 2026-11-25): 6,523 raw →
  **6,520 sellable** (3 items excluded: `PB-DIG-6621` price 0, `PB-DIG-6622/6623`
  unpublished test products — nothing invented, nothing missing).
- The 32 business services were **removed** from the feeds: their `/img/*` images
  return 403 and `/product/PB-SVC-*` has no landing page — Google would disapprove
  every one of them. Products-only feed = clean diagnostics.

---

## The one remaining step (owner, ~2 minutes)

The service account authenticates fine and the Content API is enabled, but Google
reports **zero Merchant Center accounts linked** to it. Pick either option:

### Option A (recommended — fully automated afterwards)

1. Sign in at <https://merchants.google.com> with your Google account.
   Create a Merchant Center account if you do not have one yet.
2. Complete **Business information**, then **verify and claim
   `playbeat.digital`** under Business information → Website:
   - easiest: send me the `googleXXXX.html` verification file and I deploy it to
     the site root in ~1 minute; or
   - I can wire a KV-driven `<meta name="google-site-verification">` head tag and
     you paste the content string — also ~2 minutes. Say which you prefer.
3. **Settings → People → Add user** → paste:
   `ais-gemini-key-76553cee74a0467@695434890624.iam.gserviceaccount.com`
   → role **Admin** (or Standard) → Add.
4. Tell me "added" — I run the push: 6,520 products upserted via
   `products/batch` (33 batches of 200, ~2–3 minutes), then I verify with a
   product listing round-trip.

### Option B (consent as your own Google account)

1. Open this URL and approve (use the account that owns/creates the Merchant
   Center):

   <https://accounts.google.com/o/oauth2/v2/auth?client_id=695434890624-8tr428gov5shfd113kjlkp5g7enbbulb.apps.googleusercontent.com&redirect_uri=https%3A%2F%2Fgen-lang-client-0365890093.firebaseapp.com%2F__%2Fauth%2Fhandler&response_type=code&scope=https%3A%2F%2Fwww.googleapis.com%2Fauth%2Fcontent&access_type=offline&prompt=consent>

2. You land on a Firebase page that may look broken — that's fine. Copy the **full
   URL from the address bar** (it contains `?code=…`) and paste it back to me.
3. I exchange it for a refresh token and push as above.

### Option C (no API at all — do it yourself in the browser)

The feeds are live **right now**, so you can skip the API entirely:

1. merchants.google.com → **Products → Feeds → Add primary feed**
   - Country `United States`, Language `English`
   - Fetch: **Scheduled fetch, Daily**
   - URL: `https://playbeat.digital/data/google-shopping-feed-usd.xml`
2. Repeat with country `Pakistan` and
   `https://playbeat.digital/data/google-shopping-feed-pkr.xml`
3. Shipping preset: **Digitally delivered goods** (no rates needed).

Whichever path you choose, the website must be verified/claimed before listings go
live (step A2).

---

## Commands (already wired, run from `/home/z/my-project`)

```bash
python3 scripts/google_shopping_push.py --dry-run --limit 3   # inspect payloads (no auth needed)
python3 scripts/google_shopping_push.py --list-accounts       # detects the gate, prints the SA email
python3 scripts/google_shopping_push.py --push                # diff + batch upsert (inserts new, updates changed)
python3 scripts/google_shopping_push.py --auth                # fallback consent flow (Option B)
```

Auth precedence: OAuth refresh token (`scripts/gshopping_token.json`, mode 600) →
service-account JWT (`upload/gen-lang-client-0365890093-65dcca902fb6.json`).
Refreshes are automatic; nothing interactive is stored in logs.

## Feed regeneration (whenever the catalog changes)

```bash
# refresh the KV snapshot, then rebuild index + feeds, then redeploy the worker
curl -H "Authorization: Bearer $(cat scripts/cf_token_334b708f.txt)" \
  "https://api.cloudflare.com/client/v4/accounts/334b708ffc14a0b4d48ebfa47634b423/storage/kv/namespaces/bcc870e4a4b24a08b7b110a1c86a7b3e/values/pb:catalog:v1" \
  -o /tmp/kv-catalog.json
python3 scripts/build_storefront_data.py && python3 scripts/gen_google_feed.py
cd pbwork && CLOUDFLARE_API_TOKEN=$(cat ../scripts/cf_token_334b708f.txt) \
  CLOUDFLARE_ACCOUNT_ID=334b708ffc14a0b4d48ebfa47634b423 npx wrangler deploy
```

Merchant Center scheduled fetch then picks up changes automatically (daily).

## Compliance notes for digital keys (unchanged from the original runbook)

- `identifier_exists: no` — keys sold under "Playbeat Digital" have no GTIN/MPN.
- Virtual currency items (e.g. some Fortnite packs) are frequently disallowed by
  Google — expect a handful of diagnostics; harmless.
- Prices sync from the same KV source as the storefront (USD feed + PKR feed at
  the store's published PKR prices).
- All landing pages verified live: `/product/<code>` opens the product modal for
  every listed item (headless-browser verified 2026-11-28).

## Files touched today

- `pbwork/dist/data/storefront-index.json` (+ copy in `download/`) — deployed
- `pbwork/dist/data/google-shopping-feed-usd.xml`, `-pkr.xml` (+ copies in `download/`) — deployed
- `scripts/google_shopping_push.py` — rewritten (SA auth, batch upsert, diff)
- `scripts/build_storefront_data.py` — new (index builder)
- `scripts/gshopping_sa_probe.py`, `scripts/gshopping_enable_api.py` — new (auth probes; keep for reference)
- `download/verify-playbeat-deeplink-full-catalog.png` — deep-link proof screenshot
- Worker `playbeat-digital` redeployed (no JS changes — assets only), version `44ed991f`
