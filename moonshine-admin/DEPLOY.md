# PlayBeat Digital — MoonShine Admin Panel (Laravel + MoonShine v5)

Real [MoonShine](https://github.com/moonshine-software/moonshine) v5 (Laravel 13, PHP 8.4) admin panel for the
PlayBeat Digital sales operation. This **supersedes** the earlier Argon-style Next.js dashboard
(`playbeat-argon-admin-dashboard.zip`, kept as an archive): the MoonShine panel is now THE dashboard.

Everything shown in the panel is real PlayBeat data: 84 CRM leads seeded verbatim from
`playbeat-sales-crm.csv`, the 2-invoice USDT ledger from `usdt-invoice-ledger.json`, and all 32
outreach log entries from the sent logs (including the honest dispatch-1 bounce history).

## Modules

| Module | What it does | Data source |
| --- | --- | --- |
| **Overview** | Revenue truth banner, 4 metric cards (verified sales / invoiced-unverified / pipeline EV / leads), live on-chain watch of the last 50 confirmed USDT inflows with invoice matching, MFD negotiation card | Live TronGrid → Tronscan scan (45 s cache) + seeded tables |
| **Payments · USDT rail** | Rail constants, live **rule-by-rule verify console** (contract → recipient → exact amount → collectible status → 15+ solidified confirmations), invoice ledger, live inflow watch, "mark paid-verified" flow that re-verifies on-chain before flipping | Live chain + invoices table |
| **WhatsApp rail** | Live rail status from the worker (`GET /api/admin/meta/whatsapp`), password→token exchange (token stored server-side, 12 h), send tool (only when connected), the 4-step owner fix checklist | Worker API proxy |
| **CRM pipeline** (PlayBeat Sales) | 84 leads, search, stage/country filters, score-badged table, full edit forms with the pipeline rule reminder | Leads table (seeded snapshot) |
| **Invoice ledger** (PlayBeat Sales) | USDT invoices with status badges; editing is bookkeeping only — it never constitutes verification | Invoices table |
| **Outreach log** (PlayBeat Sales) | Every outbound message with SENT/BOUNCED result and Message-ID | Outreach logs table |
| **System** | MoonShine admins & roles (owner account seeded) | moonshine tables |

## Honest-by-design rules baked in

- A sale counts **only** if a payment matches an issued invoice to the cent on the official USDT
  TRC-20 contract (`TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t`) to the official wallet
  (`TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59`) with **15+ solidified confirmations**. Explorer hash is the
  only proof; screenshots never count.
- Unmatched inflows are labelled **"unmatched (owner deposit)"** and are never revenue. The verify
  console answers **"NOT A VERIFIED SALE"** for any payment that fails any rule (e.g. the owner's own
  $1.00 deposit hash fails on invoice-match).
- The **official go signal for delivery remains the worker endpoint**
  `playbeat.digital → GET /api/payments/usdt/verify`. This panel applies identical rules for
  panel-side bookkeeping; treat its verdict as advisory until the worker confirms.
- The WhatsApp rail page says plainly when the rail is DOWN (`connected: false`) and never lets a
  send attempt through while disconnected.

## Requirements

- PHP **8.4+** with: `pdo_sqlite` (or pdo_mysql), `mbstring`, `openssl`, `tokenizer`, `xml`, `ctype`,
  `json`, `bcmath`, `curl`, `fileinfo`, `gd`
- Composer 2
- Any PHP host (DigitalOcean, Railway, Hetzner, Forge…). Note: **Cloudflare Workers cannot run PHP** —
  the MoonShine panel is a separate deployment; the existing `playbeat.digital` worker keeps doing
  what it does (USDT verify endpoint, WhatsApp rail, storefront).

## Install

```bash
composer install                                # also auto-publishes MoonShine assets (public/vendor/moonshine)
# if public/vendor/moonshine is missing: php artisan vendor:publish --tag=laravel-assets --force
cp .env.example .env
php artisan key:generate
touch database/database.sqlite          # when using SQLite

# set PANEL_ADMIN_EMAIL / PANEL_ADMIN_PASSWORD (or *_HASH) and WORKER_* in .env
php artisan migrate --seed              # seeds owner admin + PlayBeat snapshot
php artisan serve                       # http://127.0.0.1:8000/admin
```

Login: the email in `PANEL_ADMIN_EMAIL` + the password you put in `.env` (in this sandbox the seed
used the owner password hash, hashed at seed time — never stored in code).

## Refreshing the data snapshot

The seed JSONs were generated from the real files by
`scripts/moonshine_seeddata.py` (host repo): it reads `download/playbeat-sales-crm.csv`,
`download/usdt-invoice-ledger.json` and `download/outreach-drafts/sent-log-*.md` and writes
`database/seeders/data/*.json`. Re-run it when the CRM/ledger/logs change, copy the new JSONs into
the project, then `php artisan db:seed --force` (seeders only fill empty tables; or truncate first
for a full refresh). Ongoing edits can also be made directly in the panel UI.

## Deploy notes

- On a VPS: `php artisan migrate --seed`, point the vhost at `public/`, set
  `APP_ENV=production`, `APP_DEBUG=false`; make `storage/` + `bootstrap/cache` writable.
- Schedule nothing extra: live scans are cached 45 s per request; the panel is pull-based.
- `WORKER_ADMIN_TOKEN` is optional — the rail page can mint its own 12 h token via the password
  exchange (stored in cache, never displayed).

## Files of interest

- `app/Services/UsdtScanner.php` — TronGrid primary / Tronscan fallback scan, solidified height, exact-cent BCMath amounts
- `app/Services/UsdtVerifier.php` — rule-by-rule verdict engine + revenue truth
- `app/Services/WorkerRail.php` — worker status/login/send proxy with nested-token normalization (`data.data.connected`)
- `app/MoonShine/Pages/{SalesOverviewPage,PaymentsPage,WhatsAppRailPage}.php` — the three custom modules
- `app/MoonShine/Resources/**` — CRM, Invoices, Outreach resources (v5 ModelResource + Index/Form pages)
- `database/seeders/{PlayBeatSeeder.php,data/*.json}` — the real PlayBeat snapshot
