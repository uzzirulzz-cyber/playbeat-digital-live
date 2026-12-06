# OAuth redirect_uri fix — PlayBeat sign-in (GitHub · Facebook · Firebase)

Date: 2026-11-24 · Site: https://playbeat.digital/login · Firebase project: `spry-function-g6shk` (number `22461757190`)

---

## TL;DR — the three console changes (copy-paste values below)

| # | Where | What | Priority |
|---|-------|------|----------|
| 1 | **GitHub** Developer settings (OAuth App `Ov23licOgVD6KrPerFbH`) | Set **Authorization callback URL** = `https://spry-function-g6shk.firebaseapp.com/__/auth/handler` | **REQUIRED — this is the error you saw** |
| 2 | **Firebase** Console → Authentication → Settings → Authorized domains | Add 7 domains (list below) | Required for sign-in on www.* / .online storefronts |
| 3 | **Meta** developers.facebook.com (app `2326310381542786`) | Verify **Valid OAuth Redirect URIs** contains the same handler URL | Verify / add if missing |

The one-liner you will paste in GitHub (and Meta):

```
https://spry-function-g6shk.firebaseapp.com/__/auth/handler
```

No trailing slash, exactly `https://`, exactly the domain above.

---

## 1. Diagnosis — what actually happened

The message *"The redirect_uri is not associated with this application. The application might be misconfigured…"* is **GitHub's own error page**, not Firebase's. It appears when GitHub compares the `redirect_uri` in the sign-in request against the **callback URL registered on your GitHub OAuth App** and finds no match. At that moment Firebase was not consulted at all.

Live capture of all three OAuth popups on `https://playbeat.digital/login` (headless Chromium, 2026-11-24):

| Provider | Client ID sent | `redirect_uri` sent by Firebase | Result |
|----------|----------------|-------------------------------|--------|
| Google | `22461757190-13agjkv78qncrul9sfjmmu2c24e7mja1` | `https://spry-function-g6shk.firebaseapp.com/__/auth/handler` | OK — Google account chooser rendered, no mismatch |
| **GitHub** | `Ov23licOgVD6KrPerFbH` | `https://spry-function-g6shk.firebaseapp.com/__/auth/handler` | **Your error** — registered callback ≠ this URL |
| Facebook | `2326310381542786` | `https://spry-function-g6shk.firebaseapp.com/__/auth/handler` | FB login page rendered (whitelist is only validated *after* FB login — must verify) |

Firebase-side values that were **verified correct** (no change needed for this error):

- Worker + `/login` page use `authDomain: "spry-function-g6shk.firebaseapp.com"` — matches the `redirect_uri` above.
- Firebase `authorizedDomains` (read via Identity Toolkit API) already contains `spry-function-g6shk.firebaseapp.com`, `playbeat.digital`, `playbeat.live`, `playbeatdigital.world`, `playbeatarena.asia`, `playbeattv.buzz`.

So: **the fix for your error is one field in GitHub**, plus the domain housekeeping in sections 3.

---

## 2. Fix 1 — GitHub OAuth App callback (fixes the reported error)

1. Open <https://github.com/settings/developers> (GitHub account that owns the app).
2. Click the PlayBeat OAuth App (client ID `Ov23licOgVD6KrPerFbH`).
3. In **Authorization callback URL**, replace whatever is there with exactly:

   ```
   https://spry-function-g6shk.firebaseapp.com/__/auth/handler
   ```

4. Click **Update application**.

Typical causes of this exact error, in case it was one of these:
- callback left as `http://localhost:…/__/auth/handler` (emulator default),
- callback pointing at `playbeat.digital/__/auth/handler` or the `.web.app` domain instead,
- trailing slash (`…/handler/`) — GitHub matches exactly, slash breaks it.

GitHub allows **one** callback URL — the Firebase handler URL above is the correct one; sign-ins from all PlayBeat sites go through that single handler.

---

## 3. Fix 2 — Firebase Authorized domains (sign-in on the other storefronts)

The storefronts are reachable on **www variants and two extra domains** that are *not* in the Firebase list. Sign-in from those origins will fail with Firebase error `auth/unauthorized-domain` once providers are fixed. Verified live today:

| Origin tested | Status today | In authorizedDomains? |
|---|---|---|
| `www.playbeat.digital` (serves the store, `/login` returns 200) | 200, no redirect to apex | **missing** |
| `www.playbeat.live` | 200, no redirect | **missing** |
| `www.playbeatdigital.world` | 200, no redirect | **missing** |
| `www.playbeatarena.asia` | 200, no redirect | **missing** |
| `www.playbeatarena.online` — "Playbeat Arena Europe" (apex redirects to www) | 200 | **both missing** |
| `playbeatarena.online` | 301 → www | **missing** |
| `www.playbeattv.buzz` — "Playbeat TV" (apex redirects to www) | 200 | **missing** (only apex is authorized) |

Add in **Firebase Console → Authentication → Settings → Authorized domains → Add domain**:

```
www.playbeat.digital
www.playbeat.live
www.playbeatdigital.world
www.playbeatarena.asia
playbeatarena.online
www.playbeatarena.online
www.playbeattv.buzz
```

(7 entries, one per Add-domain click. Existing entries stay untouched.)

---

## 4. Fix 3 — Meta / Facebook app (verify — likely the same problem as GitHub)

Facebook validates the redirect URI whitelist only *after* the user logs into Facebook, so the failure would appear one step later than GitHub's. To be safe:

1. <https://developers.facebook.com/apps/2326310381542786/fb-login/settings/>
2. **Valid OAuth Redirect URIs** — make sure this exact URL is present (add + Save if not):

   ```
   https://spry-function-g6shk.firebaseapp.com/__/auth/handler
   ```

3. Keep **Enforce HTTPS** and **Strict Mode** enabled (they are fine as-is).

---

## 5. How to re-test after the clicks (2 minutes)

1. Open <https://playbeat.digital/login> in a normal browser.
2. **Continue with GitHub** → expected: GitHub's *"Sign in to continue to …"* / authorize page (no "redirect_uri is not associated"). After authorizing you land back on `/login` signed-in.
3. **Continue with Facebook** → expected: Facebook consent dialog → back to `/login` signed-in.
4. From any other storefront (`https://www.playbeat.live/login`, `https://www.playbeatarena.online`, etc.) → sign-in should work instead of `auth/unauthorized-domain` (needs Fix 2 completed).
5. Google was already working and needs no change.

The account area used after sign-in is <https://playbeat.digital/account> (profile / notifications / security / orders).

---

## 6. Verified today while diagnosing (no action needed)

- **Signup → checkout chain is live and passing end-to-end** (22/22 checks): `/account` guards anonymous users → `/login?next=%2Faccount`; profile (`displayName`, phone), notification prefs, session list + revoke-other-sessions all work; a manual checkout order created while signed in gets the customer's `customerUid` attached automatically and shows in **Account → Orders**. Script: `scripts/e2e_account_flow.py`.
- The Cloudflare Worker needed **no changes** for this fix — nothing to redeploy.
- `playbeattv.global` still does not resolve in DNS (dead domain) — unrelated to sign-in; the live TV property is `playbeattv.buzz`.
