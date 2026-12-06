# PlayBeat.Digital — User Account Profile (My Account) Update

**Date:** 2026-11-28 · **Worker:** `playbeat-digital` · **Deployed version:** `239f83a9-0b9b-4fd6-be42-3ce7585241aa` · **Live:** https://www.playbeat.digital/account

## What was done

The owner uploaded a "My account" dashboard design (dark blue theme, Chakra Petch/Manrope, sidebar navigation, hero profile card). It was applied to the real account page at **`/account`** on playbeat.digital, replacing the previous simple settings page, and wired to the **existing real backend** — every number on the page comes from the signed-in session, Cloudflare KV, and the live APIs. The design's demo data ("Alex Morgan", "Gold member", 1,240 points, fake sales) was **not** carried over.

## Page structure (all real data)

| Section | Content | Data source |
| --- | --- | --- |
| Profile | Hero (cover equalizer, avatar ring, provider badge, verified tag), stats (orders / total spent / license keys / member since) | injected session user + `/api/account/orders` |
| Profile | Personal details form: name, phone, email (read-only), timezone, company, job title, bio + counter | `POST /api/account/profile` |
| Profile | Profile strength ring; Notifications toggles (order updates / product news / security alerts) | client-side + `POST /api/account/notifications` |
| Orders | Summary tiles (paid / pending / cancelled-refunded), filter pills, order cards with status tracker, license-key chips, details panel | `GET /api/account/orders` |
| Downloads | License keys per delivered order with copy buttons + honest empty/hint states | derived from orders |
| Receipts | Payment history table (date / order / amount / status) | derived from orders |
| Security | Change password (Firebase SDK, re-authentication, provider-aware), Active sessions, Sign out other devices, Sign out | Firebase + `/api/account/sessions`, `/api/account/sessions/revoke-others`, `/api/auth/logout` |

Design decisions, to stay truthful:
- **Removed** the demo-only sections with no real backend: wishlist, customer reviews, "Gold member" points/membership, saved addresses, connected-account rows, seller ("Your sales") mode, and fake cancel/return/renew/invoice actions. Orders are read-only; the "Payments" nav item was repurposed as real **Receipts**.
- **Photo** upload stores on the device only and says so; the Firebase profile photo is used automatically when present.
- Unverified email shows an "Email not verified" warning tag; currency handling supports USD and PKR orders; totals count paid orders only.
- `/account` stays server-gated: anonymous visitors get `302 → /login?next=%2Faccount`.

## Backend change (additive)

`/api/account/profile` now also accepts and persists `company`, `role`, `timezone`, `bio` (length-capped, trimmed) in the existing KV profile doc; `loadProfileDoc`, `mergeProfileIntoUser`, `publicUserFields` extended to match. Nothing existing changed. The account logo is a new static asset `/account-logo.png`; `ACCOUNT_PAGE_TEMPLATE` was swapped wholesale.

## Verification

- **Local headless render** (QA fixtures, fetch stubbed): hero/stats/form, strength ring (88%), orders tiles + filters + details toggle, receipts table, downloads + copy, sessions, profile-save and notification-toggle toasts — all pass; desktop and mobile (bottom-nav) screenshots verified.
- **Live end-to-end**: `/account` unauth → 302; `/login` 200; `/account-logo.png` 200 image/png; a QA account was created through the **real signup flow**, verified into a real session cookie, and the live page returned the new template with the QA user injected; profile fields persisted server-side and rendered back; orders API truthfully returned `0` orders.
- **Cleanup**: QA Firebase users deleted, QA KV entries (profile doc, sessions, session indexes) deleted. Remaining keys belong to the owner's real accounts only.

## One leftover to know about

The Firebase Auth account **`qa.diag.1795866830@playbeat.digital`** (a diagnostic run whose generated password was lost before cleanup) could not be deleted — no admin credentials are available in this environment. It is an empty test account; delete it in **Firebase Console → Authentication → Users**, or send a fresh admin credential and it will be removed.

## Files

- Worker source with new template: `pbwork/worker.final.js`; page source kept editable at `pbwork/account-page-new.html` (re-run `scripts/patch_account_template.py`, then `wrangler deploy`, after editing).
- Screenshots: `account-page-desktop-profile.png`, `account-page-desktop-orders.png`, `account-page-mobile.png` (in `download/`).
