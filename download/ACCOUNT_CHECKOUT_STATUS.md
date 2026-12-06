# Playbeat Customer Account Area + Signup-to-Checkout — Shipped & Verified

Date: 2026-11-24
Live on: https://playbeat.digital (worker version `ca028249-440e-4e0f-bb03-026ea86b51ea`)
Design reference: Dribbble shot 27101994 (SaaS Settings Account Management UI — Notifications / Security), adapted to the storefront's dark navy theme with the same left-profile / right-notifications+security split.

## What was built

### 1. Account settings page — `/account`
Worker-rendered SaaS-style page (redirects to `/login?next=%2Faccount` when signed out):

- **Profile** — avatar (photo or initials), display name (editable, KV-persisted per uid), contact phone (editable), email (read-only), sign-in provider badge, save confirmation.
- **Notifications** — three auto-saving toggles: Order updates (on by default), Product news (off), Security alerts (on).
- **Security** — provider info, member-since date, active session list (current device flagged "Active" and sorted first), **Sign out other devices**, **Sign out** (clears both the server session AND the Firebase browser session).
- **Orders** — orders attached to the account (matched by uid or email): status badges (PENDING amber / PAID_FULFILLED green), totals USD/PKR, items, delivered license keys, status detail. Empty state links to the store.

### 2. New API endpoints (session-authenticated, KV-backed)
| Endpoint | Purpose |
|---|---|
| `GET /api/account/profile` | user + KV profile merged (displayName, phone, prefs) |
| `POST /api/account/profile` | save displayName / phone |
| `POST /api/account/notifications` | save prefs |
| `GET /api/account/sessions` | session list (per-uid index + list scan, current device guaranteed) |
| `POST /api/account/sessions/revoke-others` | kill every other session of this uid, prune index |
| `GET /api/account/orders` | this customer's orders incl. issued license keys |

`GET /api/auth/me` now returns the merged profile, so the storefront chip shows the edited display name.

### 3. Signup-to-checkout bridge
- **Sign-in chip** (all storefront pages): shows "Sign in" when signed out; shows the account name linking to `/account` when signed in.
- **Checkout modal bridge** (no SPA rebuild needed — injected via HTMLRewriter into `Playbeat Digital Secure Checkout`):
  - Signed out: bar under the subtitle — "Create an account so your orders and license keys stay in one place." + blue **Sign up / Sign in** button → `/login?next=%2F`.
  - Signed in: "Signed in as **name** — your orders and keys are saved to this account." + **Manage account** link.
  - Auto-prefills the checkout **email for delivery** (and mobile when known) from the account, via the React-safe native setter.
  - Re-attaches itself if React re-renders the panel.
- **Server-side attach**: `POST /api/orders/manual` now stamps `customerUid` (and falls back to the account email) from the session cookie, so every checkout is bound to the customer's account even if the SPA posts its own form values.

### 4. Login flow upgrades
- `/login?next=...` redirects to the target page after sign-in (open-redirect guarded: must start with single `/`).
- `/login` signed-in card now links to `/account`.
- Both happen for fresh sign-ins and for already-persistent Firebase sessions.

## Engineering note: KV session-index fix
Cloudflare KV `list()` lags behind fresh writes (up to ~60s cross-colo), which made brand-new sessions invisible to the sessions card and `revoke-others`. Fix: `createAuthSession` maintains a per-uid index key (`pb:auth:u:<uid>`, capped at 50) — `get()` sees fresh writes far more reliably. Session listing = index (primary) ∪ list scan (legacy), plus a guaranteed synthetic "this device" row; revocation deletes the union and prunes the index.

## Verification

### REST E2E — `scripts/e2e_account_flow.py` (22/22 PASS)
anon 302 → verify×2 → `/account` 200 → profile defaults → profile save → `me` merged → notifications save → sessions ≥2 with exactly one current → revoke-others → other session 401 → catalog SKU → manual order created **with `customerUid` auto-attached** → order visible in `/api/account/orders` → admin cleanup deleted the test order.

### Real-browser E2E (headless Chromium)
- `/login?next=%2Faccount` → email sign-in → **auto-redirected to /account**; page fully rendered (avatar, badges, toggles, sessions with current device first, orders empty state).
- Notification toggles round-trip save (`productNews` false↔true persisted).
- Storefront chip shows "PB Test User" → links `/account`.
- Checkout modal signed-out: **Sign up / Sign in** bar visible in-panel (screenshot `checkout-signed-out-v2.png`).
- Checkout modal signed-in: "Signed in as PB Test User…" bar + **email prefilled** with the account email (screenshot `checkout-signed-in-v2.png`).
- `/account` Sign out → server session 401 AND reopening `/login` stays on the providers card (Firebase session cleared).

## Files
- `scripts/account_page.html` — account page source template
- `scripts/patch_worker_account.py` — patch 1 (page + endpoints + chip/bridge v1)
- `scripts/patch_worker_sessions_index.py` — patch 2 (KV session index)
- `scripts/patch_worker_checkout_bar.py` — patch 3 (bar into visible panel)
- `scripts/patch_worker_account_signout.py` — patch 4 (Firebase sign-out)
- `scripts/e2e_account_flow.py` — REST E2E suite
- `pbwork/worker.final.js` — deployed worker source

## Notes
- Profile display name/phone/prefs are stored in KV per uid (`pb:auth:p:`) — they do not write back to Firebase (no admin credentials for project `spry-function-g6shk`); the Firebase displayName remains the fallback.
- The manual test order created during E2E was deleted via the admin API; a `pb-autotest-20261124@playbeat.digital` test account remains in Firebase Auth (harmless, deletable in console).
- Session/notice: notification prefs are stored but no email-sending pipeline exists yet — they are ready for a future mailer integration.
