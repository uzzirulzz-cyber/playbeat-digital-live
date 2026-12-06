# PlayBeat Argon Admin Dashboard — deploy guide

Sales command console for PlayBeat Digital (Next.js 16 + TypeScript + Tailwind 4),
styled with the Argon Dashboard design system (user-selected; Argon Dashboard is an
open-source Creative Tim design — recreated here as Tailwind tokens, no Bootstrap
dependency, no Pro license needed).

## Modules

1. **Sales Overview** — live on-chain revenue truth (TronGrid scan, invoice match,
   15+ confirmations gate), offered invoices, PB-L-0051 deal card.
2. **CRM Pipeline** — all 71 leads with scores/stages/follow-ups (snapshot from
   `playbeat-sales-crm.csv`), search + status filters + deal detail dialog.
3. **Payments · USDT** — invoice ledger + rule-by-rule on-chain verify console
   (official contract, official wallet, exact-amount match, confirmations,
   collectible status). Explorer hash is the only proof.
4. **WhatsApp Rail** — live Meta WhatsApp Cloud API status via the playbeat.digital
   worker (admin-session proxy), owner token-fix checklist, send tool + one-click
   wa.me handoff fallback.
5. **Outreach Log** — dispatch history with Message-IDs, daily outbound counter
   (cap 40–60), human-reply tracking.

## Data snapshots

`scripts/dashboard_snapshot.py` regenerates `src/data/{crm,outreach,ledger}.json`
from the real files in `download/`. Run it before a build to refresh:

    python3 scripts/dashboard_snapshot.py

The revenue/verify endpoints always do LIVE TronGrid checks; only the CRM/outreach
tables are build-time snapshots. The invoice ledger is read live from
`download/usdt-invoice-ledger.json` when present, with the bundled snapshot as
fallback.

## Worker connection

The topbar "Connect worker" chip posts the admin password to the worker
`/api/admin/login` through this app's server proxy (`/api/sales/whatsapp`), stores
the 12h session token in the browser's localStorage (same key the rest of the
PlayBeat admin uses), and never logs or persists the password server-side.

## Deploy (Cloudflare Pages)

    npm install
    npm run build          # produces standalone output
    # deploy .next/standalone + public + .next/static per Cloudflare Node.js docs

Simplest path: push this folder to a Git repo and connect it to Cloudflare Pages
(build command `npm run build`, framework preset Next.js). Set no secrets — the
worker URL (`https://playbeat.digital`) and wallet constants are hard-coded public
values in `src/lib/sales-rail.ts`.

On Vercel: import the repo, framework auto-detected, deploy.

## Honest-state notes

- Verified sales currently **0 / $0.00** — the dashboard reports whatever the
  chain says; nothing is simulated.
- The WhatsApp rail is DOWN until the owner completes the 4-step Meta token fix
  (shown inside the module).
- Legacy admin routes (`/orders`, `/catalog`, `/inquiries`, `/integrations`,
  `/login`) are untouched and keep their original theme; the sales console lives
  at `/`.
