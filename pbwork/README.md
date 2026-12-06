# playbeat-digital worker — recovered + deploy workspace (2026-11-23)

The original source repo was lost in a sandbox recycle. This workspace was
rebuilt from the live deployment (ground truth).

## Files

| File | What it is |
| --- | --- |
| `worker.final.js` | **Deployed bundle** (version `88fdb2f8-8f15-4c0d-9f7a-a2bebf4a5abe`, deployed 2026-11-23 ~19:40 UTC). Adds WhatsApp phone-ID probes + one-click Meta OAuth connect (`/oauth2/meta/start` + `/oauth2/meta/callback`). |
| `worker.patched.js` | Earlier bundle: WhatsApp phone-ID probes only (version `9141ef1c`). |
| `worker.js` | Pristine live bundle as downloaded from the API (pre-patch archive). |
| `current-worker.js` | Readable pre-bundle source of the live worker (extracted from the deployed sourcemap `worker.js.map` sourcesContent). Use this as the base for future edits. |
| `worker.src.js` | STALE — older source (missing metaDebugToken/metaScopeGaps). Do not deploy. |
| `catalog-seed.json` | Catalog seed used by older builds (extracted from an old sourcemap). |
| `wrangler.jsonc` | Deploy config: name `playbeat-digital`, KV `PLAYBEAT_KV` = `bcc870e4a4b24a08b7b110a1c86a7b3e`, assets binding `ASSETS` from `./dist`, `run_worker_first` for `/api/*`, `/oauth2/*`, `/ads.txt`. |
| `dist/` | Asset mirror (index.html + assets/index-CB80RdSZ.js + assets/index-n7cnFZQZ.css + robots.txt). Byte-identical to the deployed assets; ads.txt is worker-generated. |
| `live-index.html`, `live-assets/` | Reference copies fetched from the live site. |
| `deployed-playbeat-digital.js` | Original multipart API download (archive). |

## One-click Meta connect (added 2026-11-23)

`https://www.playbeat.digital/oauth2/meta/start` — 302 to the Meta OAuth dialog
requesting all 9 required scopes with `auth_type=rerequest`. The callback page
self-saves the token via localStorage admin session → `/api/admin/meta/token`.

- Response type: `code` when app credentials are saved (panel → Meta Platform
  card → Save app), `token` (implicit) otherwise.
- One-time app settings requirement: add `https://playbeat.digital/oauth2/meta/callback`
  to the app's Valid OAuth Redirect URIs (App Dashboard → Facebook Login → Settings).
  If a scope shows "Invalid scope" in the dialog, add the corresponding product
  (WhatsApp / Instagram Graph API) to the app first.
- With app credentials saved, code flow + auto long-lived (60-day) exchange is
  applied on save.

## Deploy

```bash
cd /home/z/my-project/pbwork
CLOUDFLARE_API_TOKEN=$(cat ../scripts/cf_token.txt) npx wrangler deploy
```

Worker secrets (managed via dashboard/API, not in files): ADMIN_PASSWORD,
GOOGLE_ADSENSE_CLIENT_ID/SECRET, GOOGLE_API_KEY,
GOOGLE_OAUTH_INSTALLED_CLIENT_ID/SECRET, GOOGLE_SERVICE_ACCOUNT_JSON,
META_ACCESS_TOKEN, TIKTOK_CLIENT_KEY/SECRET.

Admin panel password (fallback, live-verified 2026-11-23): `<redacted-for-backup>`
(only used when the ADMIN_PASSWORD secret is unset; the secret is currently set
to this same value).

## Integration state (2026-11-23)

- AdSense embed: live on storefront, publisher `ca-pub-9777611286139666`.
- AdSense Management API: wired to Google service account (secret
  `GOOGLE_SERVICE_ACCOUNT_JSON` + KV `pb:google:sa:v1`, RS256 JWT minted in
  worker). Pending user-side: enable the API on project `gen-lang-client-0751379865`
  + add the SA email as a Read user in AdSense. See
  `download/ADSENSE_SETUP_STATUS.md`. OAuth consent path (Fix A/B) still works
  and takes precedence once connected.
- Meta token: user kept pasting public_profile-only tokens. Saved token of
  2026-11-23 ~19:15 UTC (identity Muhammad Uzair, app PlayBeat Social CRM) had
  only public_profile. Use the one-click connect link above instead of manual
  pastes — it requests every scope in the dialog.
- WhatsApp: needs Phone Number ID in the Meta config card; worker probes it
  directly (patch).
- Facebook/Instagram: need pages_show_list + pages_read_engagement
  (+ instagram_basic) and the Page selected during generation — all requested
  by the connect link.
- TikTok: app configured; pixel/token set via panel config (KV pb:tiktok:config:v1).
