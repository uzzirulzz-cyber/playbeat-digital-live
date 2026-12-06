# playbeat-inventory — Dark Storefront Theme applied & verified (2026-11-28)

Owner instruction: "apply the updated changes to storefront", delivered as the
"PlayBeat.Digital — Dark Storefront Theme" package (5 files in `upload/`).
Target repo from the package README: `https://github.com/uzzirulzz-cyber/playbeat-inventory.git`
(public Vite + React 19 + TS app). Cloned at HEAD `5c5e9fb2d46e45771987f1ec7753cb3e28e6ab46`,
changes applied exactly per the package README, verified, committed locally.

## What was applied (per README instructions)

| File | Action | Result |
| --- | --- | --- |
| `src/components/Storefront.tsx` | **New** | 437-line public storefront: sticky header, hero + glow orbs, 8-cell category bar, "Top Picks for You" cards, Premium Access banner with brand tiles, stats band, Why Choose grid, CTA band, full footer |
| `src/App.tsx` | **Replace** | `<Storefront/>` is now its own view; light admin topbar only renders in Product Manager / Landing CMS; storefront user icon opens the dashboard; login unchanged (`admin@playbeat.digital` / `playbeat1122`) |
| `index.html` | **Replace** | Title "PlayBeat.Digital — Your World of Digital Possibilities", real meta/OG tags, Inter font from Google Fonts |
| `src/index.css` | **Append** | `storefront-theme.css` appended verbatim (+950 lines, all `pb-` prefixed; original 1,243 lines untouched) |

## Two fixes made on top of the package (marked, minimal)

1. **TypeScript fix in `src/App.tsx` (1 line).** The package's restructure makes
   `currentView === 'storefront'` inside the dashboard shell statically
   unreachable (TS narrows to `'manager' | 'landing'`), so `npx tsc --noEmit`
   (the repo's `lint` script) failed with TS2367. Changed to
   `(currentView as string) === 'storefront'` — zero runtime change; the
   `active` class was already dead code there. `tsc` now exits 0.
2. **CSS color fix appended to `src/index.css` (marked `PB-FIX`).** In the
   package CSS, `.pb-storefront a { color: inherit }` (specificity 0,1,1)
   outranked `.pb-btn-yellow { color: #10131f }` (0,1,0), so every
   `<a>`-tagged yellow CTA rendered near-white text on yellow
   (measured `rgb(238,243,255)` before the fix). Restored intent without
   touching hover states:
   - `.pb-storefront a.pb-btn-yellow { color: #10131f; }` (dark label on yellow)
   - `.pb-storefront a.pb-view-all { color: var(--pb-blue-soft); }`
   The same specificity quirk also slightly lightens the resting color of the
   8 category cells (intended `#c9d6f2`, renders `#eef3ff` — visually near
   identical; hover-to-white still works and was left untouched).

## Verification (all PASS)

- `npx tsc --noEmit` → exit 0
- `npm run build` (vite) → PASS: `dist/assets/index-D_36euHV.js` 285.66 kB,
  `dist/assets/index-BHpZoX0D.css` 32.63 kB
- Headless Chromium against the production build (`vite preview`):
  - Login → Product Manager table renders (light admin theme unchanged)
  - "Storefront" nav and the storefront user icon switch views in both directions
  - Storefront computed checks: bg `#03071a`, font `Inter, "Segoe UI", …`,
    hero H1 "Your World of Digital Possibilities", 8 category cells, 3 featured
    product cards (real catalog: $3.39 / $94.64 / $267.86), 4 stats, 6 feature
    cards, 8 brand tiles, yellow CTAs `linear-gradient(rgb(255,211,77)…)` with
    `rgb(16,19,31)` labels, admin topbar hidden on the storefront view
  - No page errors; screenshots:
    `download/verify-storefront-dark-theme.png` (full page),
    `download/verify-inventory-admin-manager.png`

## Deliverables

- `download/playbeat-inventory-dark-storefront.zip` — full updated project
  (no `node_modules`, no `.git`; `dist/` included so it can be served as-is)
- `download/0001-Apply-dark-storefront-theme-owner-uploaded-package.patch` —
  git patch against `5c5e9fb` (also carries a new `package-lock.json` from the
  verified `npm install`; the repo's `bun.lock` remains untouched)
- Local commit `Apply dark storefront theme (owner-uploaded package)` in
  `/home/z/my-project/playbeat-inventory/`

## UPDATE — pushed to GitHub & deployed to Cloudflare (2026-11-28, later)

Owner provided a GitHub PAT and a new Cloudflare API token (account
`334b708ffc14a0b4d48ebfa47634b423`) with the instruction "split to github and
cloudflare".

- **GitHub**: commit `8d65ac8` ("Apply dark storefront theme") pushed to
  `uzzirulzz-cyber/playbeat-inventory` `main` (`5c5e9fb..8d65ac8`, fast-forward).
  Verified via `git ls-remote`: `refs/heads/main` = `8d65ac8`.
- **Cloudflare Pages**: project `playbeat-inventory` created (production branch
  `main`) and the verified `dist/` uploaded with wrangler 4.169.0.
  - Live: https://playbeat-inventory.pages.dev — HTTP 200, title
    "PlayBeat.Digital — Your World of Digital Possibilities", serving the exact
    final build (`index-BHpZoX0D.css` 32,625 B / `index-D_36euHV.js`).
  - Served CSS re-checked live: `.pb-storefront a.pb-btn-yellow{color:#10131f}`
    and `.pb-storefront a.pb-view-all{color:var(--pb-blue-soft)}` fix rules
    present (comments are stripped by minification, so the PB-FIX marker text
    exists only in source); bundle contains the storefront + admin code.
- **Credentials**: tokens stored only in `scripts/gh_token_uzzirulzz.txt` and
  `scripts/cf_token_334b708f.txt` (chmod 600, never printed or committed).
  The new CF token is account-scoped — it verifies only via
  `/accounts/{account_id}/tokens/verify` (status: active); `/user/tokens/verify`
  reports "Invalid API Token" for this token type. The OLD `scripts/cf_token.txt`
  is now invalid (verified) — future worker deploys (playbeat-digital,
  playbeat-admin) must use `cf_token_334b708f.txt`. The R2 S3 keys from the
  owner's message were NOT needed for this task and were not stored.
- **Credential hygiene**: the GitHub PAT, CF token and R2 secret were pasted
  into chat; rotate/revoke them once no longer needed.

## Open items

- Custom domain not attached (e.g. `inventory.playbeat.digital`) — say the word
  and it will be added to the Pages project.
- The package README's "Login is unchanged" holds, but note the app still
  gates the storefront behind the login screen (unchanged from the original
  app model — anonymous visitors see "Sign in", not the storefront). If the
  storefront should be truly public, say so and the auth gate will be moved.
- Brand tiles in Premium Access (Netflix/Spotify/Disney+/HBO/Xbox/PS/prime)
  remain decorative, exactly as the package README notes.
