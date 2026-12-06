# PlayBeat — ads.txt Publisher Sync 2026-12-06

**Owner-supplied canonical line:**
`google.com, pub-8299018145418498, DIRECT, f08c47fec0942fa0`

**Deployment:** `playbeat-digital` version `8922cfec-091d-49e1-8914-0004edc648d4` (2026-12-05 17:14 UTC)

---

## 1. What was wrong

| Surface | Before (17:05 UTC) | Source of the old ID |
|---|---|---|
| `playbeat.digital/ads.txt` | `google.com, pub-9777611286139666, DIRECT, f08c47fec0942fa0` (single stale line; the new pub existed only as a second "extra" line in config that edge cache hadn't picked up) | Worker KV `pb:adsense:config:v1.publisherId` still on the template default |
| `pbwork/dist/index.html` (served shell) | `<meta name="google-adsense-account" content="ca-pub-9777611286139666">` + `adsbygoogle.js?client=ca-pub-9777611286139666` | Baked into static assets at build time |
| `pbwork/dist/assets/index-CB80RdSZ.js` | Stale admin-card UI sentence quoting the old pub | Baked into SPA bundle |
| `pbwork/worker.final.js` | `ADSENSE_DEFAULT_PUBLISHER = "ca-pub-9777611286139666"` | Hard-coded fallback |
| `playbeattv.buzz/ads.txt` | Already correct (owner's separate deployment) — served the exact owner line | n/a (not served by this worker) |

Note: the pixel-injection code path resolves the AdSense client from KV at runtime, but
`marketingPixelsHeadHtml` skips its own `<script>` when the shell already contains
`pagead2.googlesyndication.com` — so a KV-only change could **not** fix the baked-in
shell embed. A redeploy of the static assets was required.

## 2. What was changed

1. **KV config (no code change):** `pb:adsense:config:v1` → `publisherId: ca-pub-8299018145418498`,
   `adsTxtExtra: ""` (dropped the stale old-pub line). Applied via the official
   `PATCH /api/admin/adsense/config` endpoint — same path as the Integrations card.
2. **Local deployable artifacts patched** (backups with suffix `.bak-pub-20261206`):
   - `pbwork/dist/index.html` — 3× old→new (ownership meta, adsbygoogle client, comment)
   - `pbwork/dist/assets/index-CB80RdSZ.js` — 1× old→new (admin UI sentence)
   - `pbwork/worker.final.js` — `ADSENSE_DEFAULT_PUBLISHER` fallback old→new
   - Left untouched: the cosmetic `ca-pub-1234567890123456` admin input placeholder;
     live-snapshot copies (`live-index.html`, `live-assets/`, `worker-live-edge*.js`)
3. **Redeployed** `playbeat-digital` via `npx wrangler deploy` from `pbwork/` — succeeded.

## 3. Verified live (2026-12-05 ~17:15–17:25 UTC)

| Check | Result |
|---|---|
| `playbeat.digital/ads.txt` | PASS — exactly the owner line (cache-busted ×3) |
| `www.playbeat.digital/ads.txt` | PASS |
| `playbeattv.buzz/ads.txt` | PASS (already correct before this change) |
| `playbeat.digital/` embed | PASS — 3× `ca-pub-8299018145418498`, 0× old; ownership meta correct |
| `www.playbeat.digital/` embed | PASS — 3× new, 0× old |
| Smoke `/`, `/ads.txt`, `/login`, `/privacy` = 200, `/account` = 302 (auth redirect, normal) | PASS |

## 4. Observations / follow-ups

1. **`playbeattv.buzz` homepage serves no AdSense artifacts** (no `google-adsense-account`
   meta, no adsbygoogle.js). Its ads.txt is already the owner line. If AdSense site review
   for `.buzz` requires the ownership meta tag, it must be added in that deployment
   (separate from this worker — out of this repo's control).
2. **AdSense Management API integration** now resolves to the new publisher too. When the
   OAuth/service-account path is connected, authorize the account behind
   `pub-8299018145418498` — the old default account will no longer be the target.
3. **Probe script caveat:** `scripts/cf_probe_1201.py` treats HTTP 401 on `/user/tokens/verify`
   as "token invalid". The stored token in `scripts/cf_token.txt` is account-scoped and
   **does work** for Workers deploys (verified today) — the verify endpoint just rejects
   account-owned tokens. Don't rotate the token based on that probe alone.
4. Admin card at `admin.playbeat.digital/analytics` now reports the new publisher embed.

## 5. Where things live

- Sync script (login → status → PATCH → verify): `scripts/ads_txt_sync_1206.py`
- Asset patch script: `scripts/patch_pub_embed_1206.py`
- Backups: `pbwork/dist/index.html.bak-pub-20261206`,
  `pbwork/dist/assets/index-CB80RdSZ.js.bak-pub-20261206`,
  `pbwork/worker.final.js.bak-pub-20261206`
- Prior status doc (old publisher era): `download/MARKETING_PIXELS_ANALYTICS_STATUS.md`

---

# Update 2 — 2026-12-05 ~18:30 UTC (owner-issued API token, ads-txt worker fix)

Owner issued a fresh account-scoped API token (same account `334b708f…`) plus R2 S3
credentials. Stored chmod 600 as `scripts/cf_token.txt` (rotated to the new value,
temp copy removed) and `scripts/r2_creds_1206.txt`. The new token is verified working
for API reads **and** Workers deploys.

## 6. `ads-txt` worker — stale hard-coded publisher defused

The zone route `playbeat.digital/ads.txt → ads-txt` worker (modified 2026-11-23) had the
OLD publisher hard-coded. It is normally shadowed by the `playbeat-digital` custom-domain
attachment (Workers custom domains take precedence), which is why live checks passed —
but it was a landmine if routing ever changed.

**Fix deployed:** `ads-txt` v2, version `b5fa8760-570a-4042-a81b-5c38c02fee73`
(source now at `ads-txt-worker/worker.js` + `wrangler.jsonc`): reads KV
`pb:adsense:config:v1` (same key as the storefront worker) → `env.ADSENSE_PUBLISHER_ID`
→ default `pub-8299018145418498`; appends any `adsTxtExtra` lines; 10-min in-isolate
config cache. Verified directly via `https://ads-txt.uzzirulzz.workers.dev/ads.txt`.

## 7. Full verification matrix after this update

| Check | Result |
|---|---|
| `playbeat.digital/ads.txt` (apex, cache-busted) | PASS — owner line exactly |
| `www.playbeat.digital/ads.txt` | PASS |
| `ads-txt` worker direct (workers.dev) | PASS — KV-driven, owner line |
| `playbeat.digital/` ownership meta + ad client | PASS — meta `ca-pub-8299018145418498`, 3× new pub, 0× old |
| Smoke `/`, `/login`, `/privacy`, `/terms` | PASS — 200 |
| New token: scripts read + wrangler deploys | PASS (ads-txt deploy) |

## 8. Remaining gaps (not in this account / not in scope today)

1. **`playbeattv.buzz` homepage ownership meta** — zone and deployment live in the owner's
   OTHER Cloudflare account (this account only has `playbeat.digital` + `playbeat.live`
   zones; `workers/domains` lists no .buzz host). Its ads.txt is already the owner line.
   Add `<meta name="google-adsense-account" content="ca-pub-8299018145418498">` to that
   deployment's HTML head (or hand me access/a deploy path for it).
2. **`playbeat.live/ads.txt`** (Pages project `playbeat-live-app`) still carries a second
   line with the old `pub-9777611286139666`, and its homepage has no ownership meta.
   Same class of cleanup as above — say the word and it will be synced the same way.
3. R2 S3 credentials stored but untouched (no storage work was requested).

---

# Update 3 — 2026-12-05 ~18:55 UTC (Live TV fixed at playbeat.digital, data mirrored from playbeat.live)

**Owner request:** read data from playbeat.live → embed + fix live TV at playbeat.digital.

**Root cause:** the storefront's Section 3 "Live TV" embedded an iframe of
`https://stream.playbeattv.buzz`, which returns **HTTP 403** (Cloudflare block page) —
the whole section was a dead embed.

**Data extracted from playbeat.live** (its SPA bundle embeds the channel array):
`scripts/livetv_from_live_1206.json` — **72 free-to-air channels**, all HLS (.m3u8),
8 categories (News 14, Music 11, Entertainment 11, Movies 8, Documentary 8, Sports 7,
Kids 7, Lifestyle 6), numbered 101+, with logos, countries, quality, hue.
Also present in the .live bundle: an XMLTV EPG grid and 45 free VOD movies —
out of scope for "live tv", available on request.

**Fix deployed** (`playbeat-digital` version `10bfde77-5bb3-412c-a922-d21a0b243651`):
1. New self-hosted **`/live-tv` page** served by the worker (same route pattern as
   /privacy /terms, pixels + AdSense meta injected): dark PlayBeat theme, HLS player
   (hls.js vendored at `/assets/hls.min.js`, 415 KB, same-origin), category chips,
   live search, numbered channel grid, graceful per-channel error messages.
2. Storefront bundle patched: iframe `src` and "Open Live TV" `href` now point to
   `/live-tv` (same-origin — no more 403). Backups: `*.bak-livetv-20261206`.
3. No AI chat box on the new page (task-① leftover: the old iframe host carried one;
   it no longer appears anywhere in the Live TV section).

**Verification (2026-12-05 ~18:50 UTC):**
- `/live-tv` → 200, 43 KB, 72 channels embedded (Al Jazeera → Telugu One), AdSense meta ✓
- `/assets/hls.min.js` → 200 (415 KB)
- Stream health: **72/72 manifests return valid `#EXTM3U`** (parallel check,
  `scripts/stream_health_1206.py`)
- Playwright visual QA: player auto-starts Al Jazeera (real video frames), 72 cards,
  active-card highlight, no error box; storefront iframe resolves to
  `https://playbeat.digital/live-tv` (screenshots `scripts/shot-livetv-top.png`,
  `shot-livetv-grid.png`)
- Smoke `/`, `/live-tv`, `/ads.txt`, `/login`, `/privacy` all 200; AdSense artifacts
  unchanged (meta + ads.txt still the owner publisher from Updates 1–2)

Scripts: `scripts/extract_livetv_from_live_1206.py` (bundle → JSON),
`scripts/build_livetv_embed_1206.py` (page + worker/bundle patch),
`scripts/shot_livetv_1206.py` (visual QA).
