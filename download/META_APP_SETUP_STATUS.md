# PlayBeat Social CRM - Meta App Setup Status

Saved: 2026-11-23 19:54 UTC (11:54 PST)

## What was done

1. **App credentials verified against Meta** (`/debug_token` with `appId|appSecret` caller):
   - App ID: 2326310381542786
   - Display name: PlayBeat Social CRM
   - App secret: valid (stored complete, masked `...1b70` here on purpose)
2. **Saved to the live worker's KV** (namespace `bcc870e...`, worker `playbeat-digital`):
   - `pb:meta:app:v1` = `{appId, appSecret}` — read back and confirmed
3. **Saved locally**: `scripts/meta_app_credentials.txt`, and `scripts/meta_save_credentials.py`
   (re-runnable idempotent script; previous KV values backed up to
   `scripts/kv_backup_pb_meta_token_v1.json` / `scripts/kv_backup_pb_meta_app_v1.json`)

## Token states

| Token | Status |
| --- | --- |
| Graph Explorer token in `scripts/meta_token.txt` | EXPIRED 11:00 PST (19:00 UTC). Too old to exchange for a long-lived token. |
| Token currently in panel KV (`pb:meta:token:v1`, user Muhammad Uzair, scope `public_profile`) | Expires 20:00 UTC (minutes after this was written). Panel will show "expired". |
| `scripts/meta_whatsapp_token.txt` (`EAAPhQ...`) | Belongs to a DIFFERENT Meta app ("App_id in the input_token did not match the Viewing App"). Not usable under the new app; harmless because the worker falls back to the main token record. |

## Why this fixes the 1-hour token problem

The worker's save-token handler now finds app credentials in KV and automatically
exchanges every fresh USER token (`fb_exchange_token` grant) into a **60-day
long-lived token** before saving. Both paths benefit:

- Paste any fresh Graph API Explorer token into the admin panel Meta Platform
  card -> saved as long-lived automatically.
- One-click OAuth: sign in at https://playbeat.digital/admin, then open
  https://playbeat.digital/oauth2/meta/start -> Facebook dialog (all 9 scopes,
  `response_type=code`) -> callback exchanges the code and self-saves the token,
  then redirects back to /admin.

Verified live: `/oauth2/meta/start` returns 302 to the Facebook dialog with
`response_type=code` (proves the worker reads the saved credentials), and
Facebook built a valid login flow with `cancel_url` pointing to
`https://playbeat.digital/oauth2/meta/callback`.

## App Review rejection: privacy policy (fixed 2026-11-24)

Meta rejected the submission with: *"Your privacy policy page at
https://playbeat.digital/privacy does not have sufficient content."*

**Root cause:** `/privacy` had no privacy policy at all — it fell through to the
SPA's index.html (the bundle contained a single "Privacy" footer link and no
policy text), so the reviewer saw a storefront with no policy content.

**Fix (deployed, worker version `c29031d2`):**
- `GET /privacy` is now server-rendered by the worker (no login, no JS, crawlable,
  19 KB): summary box, controller identity + contact emails, all 9 requested
  permissions mapped to exact data and purpose in a table, storefront + technical
  data, use purposes, sharing, Meta Platform Terms commitments (no selling, no
  data brokers/aggregators), retention + Data Deletion instructions (email +
  Facebook "Apps and Websites" removal), GDPR/CCPA rights, security, children,
  international transfers, changes, contact. App ID 2326310381542786 is named in
  the policy so the reviewer can match it.
- `GET /terms` added too (Terms of Service) — reviewers often check it.
- Both added to `wrangler.jsonc` `run_worker_first` so the asset layer cannot
  shadow them. Regression checks after deploy: `/oauth2/meta/start` still 302s,
  `/api/health` OK, `/admin` SPA OK.
- Source copies: `pbwork/privacy.html`, `pbwork/terms.html` (patch script
  `scripts/patch_worker_legal_pages.py`); user copies in
  `download/privacy.html`, `download/terms.html`.

**Retry checklist (your side in Meta App Dashboard):**
1. App Settings -> Basic: Privacy Policy URL = `https://playbeat.digital/privacy`
   (already correct), Terms of Service URL = `https://playbeat.digital/terms`.
2. Category + business verification details as requested by the submission flow.
3. Resubmit App Review, then reply to the rejection thread with the same URL if
   asked; reviewers open it anonymously, and it now serves the full policy.

## Remaining steps (in Meta App Dashboard - your side)

1. Add the product **Facebook Login** (or **Facebook Login for Business** on a
   business-type app) to PlayBeat Social CRM if not already added.
2. In that product's Settings -> Valid OAuth Redirect URIs, add exactly:
   `https://playbeat.digital/oauth2/meta/callback`
3. The app is in Development mode: only your own account can connect (fine for
   now). Pages/Instagram/WhatsApp/Ads advanced access needs App Review + business
   verification only when other people must use it.
4. After connecting, fill WABA ID + phone number ID in the Meta Platform card
   for WhatsApp Cloud API, and (optionally) the dataset ID + test event code for CAPI.
