# PlayBeat AdSense - Setup Status (updated 2026-11-24: API key tested - not applicable to AdSense)

Publisher: ca-pub-9777611286139666

## API key round (2026-11-24, latest)

A Google API key was provided as an alternative auth ("or auth"). Test results:

- **The key is valid**, and it belongs to project **`playbeat-507718`**
  (project number `901064982488`) - the same project as the OAuth web client.
- **Google rejects API keys on the AdSense Management API by design.** The API
  itself answered: *"API keys are not supported by this API. Expected OAuth2
  access token or other authentication credentials that assert a principal."*
  AdSense data is per-account, not per-project, so a key can never fetch it.
  The key is therefore NOT wired into the worker (there is no call it can serve).
- The 9 APIs listed with it (Analytics Hub, App Hub, App Optimize, App Topology,
  BigQuery Connection, BigQuery Data Policy, Service Usage, Service Management,
  Telemetry) are all unrelated to AdSense - none of them is the AdSense
  Management API.
- The key is stored server-side at `scripts/google_api_key.txt` (never printed)
  in case a key-compatible API is needed later. Security note: it arrived in
  plaintext chat and appears unrestricted - consider rotating it or adding API
  restrictions in Console -> Credentials.

What still unblocks the earnings panel (unchanged, see sections below):
1. **SA path**: enable AdSense Management API on project `gen-lang-client-0751379865`
   (one click: https://console.developers.google.com/apis/api/adsense.googleapis.com/overview?project=gen-lang-client-0751379865)
   + add the SA email as a Read user in adsense.google.com -> Access -> Users.
2. **OAuth path**: click Connect Google in the panel (project `playbeat-507718`)
   - then the AdSense API must also be enabled on `playbeat-507718`.

Live re-check 2026-11-24: `/api/admin/adsense/status` -> `serviceAccount.configured=true`,
`api.connected=true`; `/api/admin/adsense/analytics` -> the exact Google error
naming project `18573703566` (SERVICE_DISABLED). Token chain works; only the
console click is missing.

## OAuth connection - NEW client wired (Fix C, deployed 2026-11-24, worker version 974783e4)

A new Google OAuth **web client** was provided and is now live:

- Client: `901064982488-m2f41vrbhlgi3kndgser1ahtae9ebrnu.apps.googleusercontent.com`
  (project `playbeat-507718`)
- Registered redirect URI: `https://playbeat.digital/oauth2callback`
- Worker changes: `ADSENSE_REDIRECT_URI` switched to `/oauth2callback`, new GET
  `/oauth2callback` route (same handler as before), `/oauth2callback` added to
  `run_worker_first`, secrets `GOOGLE_ADSENSE_CLIENT_ID/SECRET` set to the new
  client.
- Verified: the panel-generated consent URL loads Google's sign-in page with NO
  `redirect_uri_mismatch` error (the old sart-506403 client had that bug).

**To connect (1 click):** Admin panel → AdSense card → Connect Google → approve.
Two Google-side requirements on project `playbeat-507718`:
1. Enable **AdSense Management API** (Console → APIs & Services → Library) if
   not already enabled.
2. If the OAuth consent screen is in "Testing" mode, the connecting Google
   account must be added as a test user (or publish the app).

## Service account fallback (deployed earlier the same day)

If OAuth is not connected, the worker falls back automatically to the service
account `ais-gemini-key-9796c8af27d347e@18573703566.iam.gserviceaccount.com`
(project `gen-lang-client-0751379865`; secret `GOOGLE_SERVICE_ACCOUNT_JSON` +
KV `pb:google:sa:v1`; RS256 JWT minted in worker). Its Google-side requirements:
enable the AdSense Management API on that project + add the SA email as a Read
user in AdSense. Either path alone makes the earnings panel live; the OAuth
refresh token takes precedence when both are present.

## Service account connection (NEW - deployed 2026-11-24, worker version a3bfe45e)

The AdSense Management API is now wired to a **Google service account**, so the
panel can pull earnings without any OAuth consent click:

- SA: `ais-gemini-key-9796c8af27d347e@18573703566.iam.gserviceaccount.com`
  (project `gen-lang-client-0751379865`)
- Stored twice for resilience: worker secret `GOOGLE_SERVICE_ACCOUNT_JSON`
  + KV fallback `pb:google:sa:v1`
- Worker mints an RS256 JWT (Web Crypto) and exchanges it for a 1-hour access
  token (cached in memory). OAuth refresh-token path still takes precedence if
  you ever complete Fix A/B below.
- Verified end-to-end: the worker successfully minted the token and called the
  AdSense API. The only remaining error is Google-side enablement (below).
- Panel `/api/admin/adsense/status` now reports `serviceAccount.configured=true`
  and `api.connected=true`.

### Your side - two clicks to go live (required)

1. **Enable the AdSense Management API** on the SA's project (signed in as the
   project owner):
   https://console.developers.google.com/apis/api/adsense.googleapis.com/overview?project=gen-lang-client-0751379865
   → Enable. (The SA itself cannot enable it - verified 403.)
2. **Give the SA access to the AdSense account**: adsense.google.com →
   Account → Access → Users → Add user →
   `ais-gemini-key-9796c8af27d347e@18573703566.iam.gserviceaccount.com` →
   role **Read**.

After step 2, the panel's earnings cards populate automatically on the next
load (15-minute cache; no redeploy needed). Bonus: enabling Content API for
Shopping on the same project + adding the SA as a user in Merchant Center
would also unlock the API push path for Google Shopping (`scripts/google_shopping_push.py`).

## Verified working right now (no action needed)

| Item | playbeat.digital | playbeat.live |
| --- | --- | --- |
| ads.txt served with correct line | YES (`google.com, pub-9777611286139666, DIRECT, f08c47fec0942fa0`) | YES (same line) |
| Ad code embedded on site | YES (adsbygoogle + ca-pub-9777611286139666) | YES (adsbygoogle + ca-pub-9777611286139666) |
| Admin panel embed card | shows publisher ID + ads.txt | - |

Both domains are revenue-ready on the serving side.

## Revenue-earning state - deep check (2026-11-24, all 5 domains)

What was verified live on playbeat.digital, playbeat.live, playbeatarena.asia,
playbeatdigital.world, playbeatarena.online:

| Layer | State |
| --- | --- |
| ads.txt (authorizes pub-9777611286139666) | OK on all 5 |
| adsbygoogle.js loader in served HTML | OK on all 5 |
| Google loader reachable (pagead2, HTTP 200) | OK |
| Manual ad units (`<ins class="adsbygoogle">` + push) | **NONE on any site** |
| Admin panel earnings API | NOT connected (SERVICE_DISABLED, see below) |

Consequence: **every site relies solely on Auto ads.** The loader script is
present, but no page defines a manual ad slot. Whether revenue actually flows
therefore depends entirely on one switch inside the AdSense account:

1. adsense.google.com -> Sites: each site must show "Ready" (not "Needs
   attention"). If playbeat.live / the arena sites were never added, add them.
2. adsense.google.com -> Ads -> By site: **Auto ads must be ON** for each site.
   If it is off, nothing renders anywhere and zero revenue is earned.
3. Quick external proof after enabling: load any site, open DevTools -> Network,
   filter `googlesyndication` - an ad request returning creative content means
   ads are serving; an empty page with just the loader means not yet.

The panel cannot DISPLAY revenue until the 2 console clicks in section
"Your side - two clicks to go live" are done - but that only blocks the
readout, not the earning itself.


## Why the admin panel is not showing earnings yet

The panel reads live AdSense data through a saved OAuth refresh token.
`pb:adsense:oauth:v1` in the worker KV is empty - no connect ever completed.

Root cause found and reproduced: the one-click connect uses the web OAuth client
(project sart-506403, client 127245361854-d7ogie1bhdijbhho4s94aia9mvgg3g5a...),
and Google rejects it with **redirect_uri_mismatch** - the redirect URI
`https://playbeat.digital/oauth2/adsense/callback` is NOT in that client's
Authorized redirect URIs. Google returns the error before the consent screen.

The access token pasted in chat (AQ.Ab8RN6JTWwX46zSdXMbl6TuwN4v6MvHEiQUctCenvPEc0DLz6A)
was rejected by Google as invalid (truncated during copy, or expired - Google
access tokens live about one hour). Access tokens alone also cannot make the
panel connection durable; a refresh token is required.

## Fix A - one-click connect (1 minute, Google Cloud Console)

1. Open Google Cloud Console (project sart-506403) -> APIs & Services ->
   Credentials -> OAuth 2.0 Client "127245361854-..." (web client).
2. Under "Authorized redirect URIs" add exactly:
   `https://playbeat.digital/oauth2/adsense/callback`
3. Save. Then in the Playbeat admin panel -> AdSense card -> click Connect
   and approve. The panel then shows account name, earnings (today / 7d /
   28d / month-to-date) automatically.

## Fix B - manual code flow (no console access needed)

The desktop OAuth client (129116469139-..., redirect http://localhost) is
already verified working with Google (no redirect error).

1. Open this consent link and approve:
   https://accounts.google.com/o/oauth2/v2/auth?client_id=129116469139-ri77dsa20jc7mu37i9l0oblpl3slfksv.apps.googleusercontent.com&redirect_uri=http%3A%2F%2Flocalhost&response_type=code&scope=https%3A%2F%2Fwww.googleapis.com%2Fauth%2Fadsense.readonly&access_type=offline&prompt=consent
2. After approving, the browser lands on `http://localhost/?code=4/0A...` -
   the page will not load; that is expected. Copy the whole `code=` value
   from the address bar.
3. Admin panel -> AdSense card -> "Manual code flow (Option B)" input ->
   paste -> save. Done: refresh token stored, panel goes live.

If Google shows an "unverified app" warning, choose Advanced -> "Go to ...
(unsafe)" (the scope is read-only AdSense data on your own client).

## Adding the domains as sites inside the AdSense account

Site management is separate from the API connection. The readonly scope
cannot add sites. Check/add in AdSense Console (adsense.google.com -> Sites):
- playbeat.digital - likely already added (it serves ads).
- playbeat.live - add it if it is not listed. ads.txt and ad code are already
  in place, so once added it typically reaches "Ready" after Google re-checks.

To add sites via API instead, a token with the FULL
`https://www.googleapis.com/auth/adsense` scope is required (the panel stores
readonly only). Ask the assistant to run the site-add once a full-scope token
(code from a consent link with the full scope) is provided.

## What the admin panel displays after connect

/api/admin/adsense/status then returns api.connected=true with account id +
name, and /api/admin/adsense/analytics feeds the earnings cards (estimated
earnings, page views, impressions, clicks, RPM, CTR for today / 7d / 28d /
month-to-date, cached 15 minutes).
