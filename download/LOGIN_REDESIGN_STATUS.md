# /login redesign — applied & live (2026-11-28)

Owner instruction: "there are minor changess apply this" — the updated
"Sign in · Playbeat Digital" page (previous design + polish layer) is now the
sign-in/sign-up page of **https://www.playbeat.digital/login**.
Worker `playbeat-digital`, version `514506f2-8d40-4cfb-a74a-a6a94bb757a3`
(deployed with the owner's new account-scoped CF token).

## What was applied

The owner's updated page 1:1 — dark navy split layout with:

- Brand side: glowing round logo with rotating conic sweep + float animation,
  orbiting rings, interactive particle-network canvas (`#net`, mouse-reactive),
  gradient headline "Press play on everything you build.", trust chips
  (Secure sign-in / One account / No spam), animated equalizer bars
- Card: Chakra Petch/Manrope type, rotating conic border + mouse spotlight,
  Google / GitHub / Facebook provider buttons with brand SVGs, Phone(SMS)/Email
  tabs, password Show/Hide, loading-spinner button state (.btn.loading),
  success panel style (.ok), mobile logo variant (.mlogo), reduced-motion guards

"Minor changes" vs the previous upload = the whole "extra polish" layer above
(canvas, equalizer, chips, card border/spotlight, loading/ok states, mobile
logo, absolute footer line).

## Functional wiring (replacing the page's demo hooks)

Same verified Firebase auth chain as before (project `spry-function-g6shk`,
SDK 11.6.0 — see `FIREBASE_AUTH_STATUS.md`):

- Google / GitHub / Facebook → `signInWithPopup` (loading state on the button)
- Phone tab → `RecaptchaVerifier` + `signInWithPhoneNumber` → SMS code step
  → confirm; email tab → sign-up first, sign-in fallback (unchanged logic)
- On auth → `POST /api/auth/verify` (7-day `pb_auth` cookie) → design's `.ok`
  panel "Signed in as …" with Manage account / Back to store / Sign out;
  `?next=` safe-redirect preserved
- Boot checks `GET /api/auth/me` (cookie session) before showing the form;
  sign-out clears server session + Firebase
- Friendly error mapping kept (wrong password, popup blocked, provider not
  enabled, etc.)

Additions to the owner's markup, all styled with the design's own classes:
`#pb-recaptcha` container + SMS code step (`#step-code`), signed-in panel
(`#done`), `.auth-ui` markers + one CSS line (`.card.done .auth-ui{display:none}`),
`robots noindex` + `theme-color` meta. The API key is still injected
server-side via the unchanged `__API_KEY__` placeholder mechanism.

## Bundle optimization

The uploaded page embedded the same 420×420 RGBA PNG logo twice (401 KB each;
verified pixel-identical by md5). Both slots now share one 640-space WebP
re-encode (42 KB, alpha preserved, visually identical at the 330px/92px
display sizes). Page: 821 KB → 138 KB; worker bundle grew ~90 KB only.

## Verified live (headless Chromium + curl, 2026-11-28)

- `/login` 200: all new markers present, all old markers gone (0), real API
  key injected (placeholder count 0)
- Full e2e sign-up on the live page: `createUserWithEmailAndPassword` →
  verify → done panel → `/api/auth/me` 200 → Sign out → auth UI back →
  `/api/auth/me` rejected; wrong-password → "Email or password is incorrect."
- Sign-in fallback (existing account) → done panel; mobile 390px: brand side
  hidden, `.mlogo` logo shown atop the card
- Untouched routes still 200: `/`, `/privacy`, `/terms`; `/api/auth/verify`
  negative test → 401 `FIREBASE_TOKEN_INVALID`
- Screenshots: `download/verify-login-redesign.png` (desktop, full),
  `verify-login-redesign-mobile.png`, `verify-login-redesign-signedin.png`

## Files

- Source of truth: `pbwork/login-page-redesign.html`
- Patch: `scripts/apply_login_redesign_20261128.py` (idempotent; backup
  `pbwork/worker.final.js.bak-login-20261128`), build:
  `scripts/build_login_page.py`, logos: `scripts/process_login_logos.py`

## Notes

- Test account created during e2e: `pb-autotest-20261128@playbeat.digital`
  (Firebase console → Authentication → Users, safe to delete).
- Real SMS delivery still requires the Blaze plan on the Firebase project
  (test numbers always work) — unchanged from `FIREBASE_AUTH_STATUS.md`.
- Storefront sign-in chip and `/account` are unchanged and keep working.
