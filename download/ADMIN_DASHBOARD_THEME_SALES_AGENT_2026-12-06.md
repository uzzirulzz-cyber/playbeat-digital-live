# PlayBeat Admin Console — Dashboard Theme + Sales Agent Module
**Date:** 2026-12-06 · **Target:** playbeat.digital/admin (= admin.playbeat.digital) · **Status: LIVE**

## What was done

### 1. Dashboard theme applied — present theme retired (owner instruction 2026-12-06)
- New preset **`pb-dashboard`** ("PlayBeat Dashboard") built from the **playbeat.live dashboard
  look**: dark warm-black oklch hue-22 canvas, red primary `oklch(58% .2 22)` (compiled
  `#d73240`), amber accent `oklch(82% .13 82)` (compiled `#eebb58`), Geist type,
  8px radius family, elevated shadows, red-glow sidebar, dark glass topbar,
  amber→red KPI rails, dark portal overlays.
- Files: `admin-next/src/admin/themes-pb-dashboard.css` (token layer + bridge, scoped
  `[data-pb-theme="pb-dashboard"]`), `AdminThemeKit.tsx` (preset registered, **applied
  default**), root `layout.tsx` (CSS import + theme-color `#1d1316`).
- Storage key bumped `pb-admin-theme` → `pb-admin-theme-v2` and the legacy key is
  **deliberately not migrated** — every device lands on the new dashboard theme once,
  including browsers that had the old choice stored. Theme Studio picker keeps
  Default / PlayBeat Premium / PlayBeat Dashboard for manual switching.

### 2. Sales worker included in the admin dashboard (daily activity)
- **New page `/sales-agent/`** ("Sales Agent — Daily Activity", sidebar CRM → Sales Agent)
  showing live data from the **`playbeat-sales-agent`** worker:
  - Last morning (04:00 UTC) / evening (15:00 UTC) cycle status with human-readable
    summaries (site HTTP, queue drafted, sends, payments checked)
  - Targets vs actual for the working day (sales 0/3 · verified revenue $0/$1,000 ·
    MTD revenue $0/$30,000 · MTD tx 0/90) + task score /100
  - Daily task blocks (Morning/Midday/Afternoon/Evening) with importance dots
  - Pipeline snapshot: leads by stage (31), outreach by status (12 draft / 7 sent),
    replies, quotes (7), USDT payments pending/verified, verified sales & revenue
  - Worker event log (latest 24, color-coded) + collapsible raw markdown daily report
- **Data path (no secrets exposed):** admin page → `GET /api/sales-agent/activity`
  (admin worker `/api/*` proxy) → **playbeat-digital worker** → **D1 binding `SALES_DB`
  → the sales agent's own D1 database** (`6d05b990-…`, read-only SQL batch over
  `reports/events/leads/outreach/replies/quotes/payments/sales`).
- **Auth:** the endpoint is admin-session gated (`isAdminProtectedPath` + Bearer HMAC
  session, same as `/api/admin/*`); unauthenticated calls return 401.
  The sales worker's `ADMIN_TOKEN` secret stays untouched (401 ≠ password; not needed).

### 3. Honest-by-design preserved
- Verified revenue displays **$0.00** until a USDT TRC-20 payment to the official wallet
  solidifies ≥15 confirmations with exact invoice match; owner deposits never counted.
- Truth-rule footnote rendered on the targets and quotes/payments cards.

## Deployments
| Worker | Version | Change |
| --- | --- | --- |
| `playbeat-admin` | `832983b7-44db-4c91-a97b-082bb6f0ad91` | new site bundle (theme + Sales Agent page + fixed home-page syntax error `const eta, setMeta]`) |
| `playbeat-digital` | `15b5754a-36e6-4af1-a403-2b345eae8cd9` | `/api/sales-agent/activity` route + `SALES_DB` D1 binding |

Old admin bundle backup: `pbwork/admin-worker/site-backup-20261206/`.

## Verification matrix (2026-12-06, post-deploy)
| Check | Result |
| --- | --- |
| admin `/` HTML carries `data-pb-theme="pb-dashboard"` | PASS |
| compiled CSS contains 43 pb-dashboard token rules + Geist | PASS |
| `/sales-agent/` static page | 200 |
| `GET /api/sales-agent/activity` unauthenticated | 401 (gate) |
| authenticated (admin login → Bearer) | 200, report day 2026-12-05, score 78, 9 tasks, 24 events, pipeline counts correct |
| storefront `/` | 200 |
| `playbeat.digital/admin` → admin host | 302 |
| ads.txt | `google.com, pub-8299018145418498, DIRECT, f08c47fec0942fa0` |
| storefront AdSense meta+client refs | 3 (intact) |
| Visual (headless browser, logged-in) | dashboard + sales-agent render dark theme correctly; overflow fix verified |

## Known minor quirk (pre-existing, upstream template)
At exactly 1280–1299px viewport width the fixed sidebar overlays the container's left
edge (tailwind-sidebar switches to in-flow at ≥1300px). Present before this change;
no action taken. Normal desktop widths (≥1300px) are unaffected.

## Secrets / credentials
- No credentials printed or exposed; CF token in `scripts/cf_token.txt` (chmod 600),
  admin password in `scripts/admin_pw_1129.txt` (chmod 600) — values never logged.
- Sales agent `ADMIN_TOKEN` secret untouched; data access is read-only via D1 binding.
