# PlayBeat Premium theme — installed & live (2026-11-28)

The owner-uploaded "PlayBeat Premium" admin theme package was installed into
the real admin console (`admin-next/`, served at https://admin.playbeat.digital)
and deployed (worker `playbeat-admin`, version `e7d2ff37-2a16-451c-b808-830766c7ec48`).
Visual-only: no routes, APIs, auth, or data logic touched.

## UPDATE — Premium is now the APPLIED DEFAULT (2026-11-28, later)

Owner instruction: "apply the css update store front and admin panel".

- `AdminThemeKit.tsx` initial state changed `'default'` → `'playbeat-premium'`:
  devices with no stored choice now load the console in the Premium look.
- A previously persisted choice (including an explicit 'Default') still wins
  via localStorage `pb-admin-theme`; Theme Studio remains one click away.
- Redeployed: worker `playbeat-admin`, version `db573b6a-0f3d-4d84-ba05-230aa11f63e0`.
- Verified headless-Chromium live: fresh context (no `pb-admin-theme` key) →
  wrapper AND `<html>` mirror both `data-pb-theme="playbeat-premium"`;
  dashboard renders navy sidebar + cyan-glow active pill + white 16px cards.
  Screenshot: `download/verify-admin-default-premium.png`.
- Storefront half of the instruction: see
  `download/STOREFRONT_PREMIUM_CSS_STATUS.md`.

## Reality vs the install package

The package assumed a `src/admin/AdminThemeKit.tsx` with a 14-preset `pa-*`
class system that does not exist in this codebase. The kit was therefore
created fresh and the premium look was ported onto the Tailwind-Admin
template's real DOM via a bridge stylesheet. The uploaded CSS is kept
verbatim as the canonical token layer, exactly as the install doc requires.

## Files (all under `admin-next/src/`)

| File | What it is |
| --- | --- |
| `admin/themes-playbeat-premium.css` | uploaded package CSS, byte-identical (diff-verified) |
| `admin/themes-playbeat-premium-bridge.css` | adaptation layer: re-declares the template's shadcn/Tailwind-4 tokens under `.pbadmin[data-pb-theme="playbeat-premium"]` — silver canvas `#edf1f8` with ambient blue/cyan light, white cards with soft layered shadows, primary `#2563eb`, navy sidebar gradient `#10203f→#081226` with cyan-glow active item (inset `#22d3ee` edge), glass topbar (78% white + 14px blur), 16px card family, silver table header band, KPI cyan→blue accent rails, Inter font; portal-mirror section themes Radix overlays; all motion under `prefers-reduced-motion` guards |
| `admin/AdminThemeKit.tsx` | Theme kit: `ThemeId` union ('default' \| 'playbeat-premium' \| 'custom'), `ThemeMeta`, `ADMIN_THEMES` registry seeded with 'default' + the 'playbeat-premium' entry EXACTLY per `AdminThemeKit.patch.diff` (canvas `#edf1f8`, side `#10203f→#081226`, accent `#2563eb`, line `#dbe3f0`, `dark:false`, `pair:'midnight-navy'`), hydration-safe `useAdminTheme()` (localStorage `pb-admin-theme`, read after mount; mirrors theme onto `<html>` for portaled overlays), `ThemeStudio` picker component |
| `app/(DashboardLayout)/layout.tsx` | wrapper div gains `pbadmin` + `data-pb-theme` via the hook |
| `app/(DashboardLayout)/layout/header/Header.tsx` | Theme Studio trigger added in both mobile and desktop header rails (existing dark/light toggle untouched) |
| `app/layout.tsx` | import order per install doc: globals.css → themes-playbeat-premium.css → bridge |

`/login` is intentionally outside the wrapper and never themed. No new npm
dependencies.

## Build & deploy

- `npm install` + `npx next build`: PASS (static export, all 8 routes prerendered)
- `wrangler deploy` of `pbwork/admin-worker`: version `e7d2ff37…`
- Live check: login page HTTP 200; served CSS chunk contains the
  `playbeat-premium` selectors

## Verified end-to-end (headless Chromium, live, 2026-11-28)

- Login (password) → dashboard renders with real data in Default theme
- Theme Studio opens in header showing both presets with swatches + checkmark
- Selecting **PlayBeat Premium** applies instantly: navy sidebar with pale-blue
  caps + cyan-glow active pill, silver canvas, white 16px cards with layered
  shadows, glass topbar, KPI accent rails, gradient primary buttons; wrapper
  attribute + `<html>` mirror + localStorage all read `playbeat-premium`
- Round-trip: selecting **Default** restores the original look pixel-exactly
  (sidebar gradient removed, tokens revert — verified by screenshot diff)
- Orders page + dashboard fully interactive after switching; no console errors
  attributable to the theme
- Screenshots: `download/verify-admin-theme-{default,studio,premium}.png`

## Known note (pre-existing, not from this change)

A React minified error #418 (hydration nuance of next-themes `enableSystem`
with static export) can appear in the console on dashboard pages. The
framework chunk where it originates (`e0dc9d4c…js`) is content-hash-identical
before and after this change (it existed in the pre-change deployment), the
login page never shows it, and every page remains fully functional — i.e.
pre-existing template behavior, unchanged by the theme. Cosmetic only.

## Using it

Admin → header palette icon ("Theme Studio") → **PlayBeat Premium**. The
choice persists per-browser via localStorage; new devices start on Default
(faithful to the package's preset-registration model). Switching back to
Default at any time is one click.
