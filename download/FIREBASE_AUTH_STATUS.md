# PlayBeat Firebase Authentication - Status (2026-11-24)

Sign-up / sign-in for the storefront is now LIVE on playbeat.digital via
Firebase Authentication (project number 22461757190, project id
`spry-function-g6shk`, API key provided in chat and stored server-side).

## What is deployed (worker version 9a0092d4)

| Route | What it does |
| --- | --- |
| `GET /login` | Worker-rendered sign-in page (dark, on-brand): Google, GitHub, Facebook popups; Phone SMS with reCAPTCHA; email sign-up/sign-in |
| `POST /api/auth/verify` | Receives a Firebase ID token, verifies it with Google's `accounts:lookup` (the key's own project), creates a 7-day session in KV, sets HttpOnly `pb_auth` cookie |
| `GET /api/auth/me` | Returns the signed-in user for the cookie session |
| `POST /api/auth/logout` | Deletes the session + clears the cookie |
| Storefront pages | A floating "Sign in" chip is injected into every storefront HTML page (skips `/admin`); after sign-in it shows the user's name |

Firebase API key stored twice for resilience: worker secret `FIREBASE_API_KEY`
+ KV `pb:firebase:key:v1`. `run_worker_first` is now `true` so the chip can be
injected into storefront HTML.

## Verified live (end-to-end, 5/5 steps passed)

1. Real Firebase account created & signed in (email provider)
2. `POST /api/auth/verify` with the real ID token -> 200 + user + session cookie
3. `GET /api/auth/me` with cookie -> 200 + user
4. `POST /api/auth/logout` -> 200
5. `GET /api/auth/me` again -> 401 (session gone)

Also verified: `/login` renders all five methods (screenshot checked), chip
present on `/`, `/products`, `/cart`, `/account` and absent on `/admin`,
all previous routes still healthy (`/privacy`, `/terms`, `/ads.txt`,
`/api/health`, Meta OAuth 302).

Test account created during the e2e test:
`pb-autotest-20261124@playbeat.digital` - safe to delete in the Firebase
console (Authentication -> Users).

## Provider state (probed live)

| Method | State | Where it comes from |
| --- | --- | --- |
| Email/password | ENABLED (verified: sign-up + sign-in work) | Firebase, already on |
| Phone (SMS) | DISABLED (`OPERATION_NOT_ALLOWED`) | Needs enabling, see below |
| Google | Unknown (no REST probe) | Check console, one click |
| GitHub | Unknown | Needs GitHub OAuth app creds |
| Facebook | Unknown | Needs Meta app + Login product |

## Your side - Firebase console (https://console.firebase.google.com -> project 22461757190)

1. **Authorized domains: DONE already** - playbeat.digital, playbeat.live,
   playbeatdigital.world, playbeatarena.asia, playbeattv.buzz are all in the
   list. Missing: `playbeatarena.online` (add if that site will use sign-in).
2. **Authentication -> Sign-in method:**
   - Google: toggle Enable (one click).
   - GitHub: enable, then create a GitHub OAuth App (github.com ->
     Settings -> Developer settings -> OAuth Apps) with callback
     `https://spry-function-g6shk.firebaseapp.com/__/auth/handler`, paste its
     Client ID + Client Secret into Firebase.
   - Facebook: enable, then in the Meta app (developers.facebook.com, you can
     reuse app 2326310381542786 or a new one) add Facebook Login with Valid
     OAuth Redirect URI `https://spry-function-g6shk.firebaseapp.com/__/auth/handler`,
     paste App ID + App Secret into Firebase.
   - Phone: toggle Enable. Real SMS requires the Blaze (pay-as-you-go) plan on
     the Firebase project; test numbers (Authentication -> Sign-in method ->
     Phone -> Phone numbers for testing) are free.
3. Until a provider is enabled, the /login page shows a clear message for that
   button ("provider is not enabled yet in the Firebase console").

## Notes

- The Firebase Web API key is public by design (client-side); its protection
  is the authorized-domains list. Consider adding an API key restriction
  (Google Cloud Console -> Credentials -> restrict to Identity Toolkit API).
- The other four sites in the network are external Next.js apps; wiring them
  to this Firebase project means adding the Firebase SDK there (the domains
  are already authorized, except playbeatarena.online).
- Worker source: `pbwork/worker.final.js`; patch script
  `scripts/patch_worker_firebase_auth.py`; e2e script `scripts/e2e_firebase_auth.py`.
