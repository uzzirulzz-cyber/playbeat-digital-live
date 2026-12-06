# PlayBeat Digital — Sales Operations Panel (Vue)

The daily-driver admin panel for PlayBeat Digital's autonomous sales operation. It replaces the
MoonShine (Laravel) panel as the active UI: same data, same truth rules, no PHP runtime needed —
a static Vue app you can host anywhere.

> UI shell based on [ngekoding/admin-panel](https://github.com/ngekoding/admin-panel)
> (Vue 3 + Vite + Tailwind starter), modernized to Vue 3.5 / Vite 5 / Tailwind 3.4 and extended
> with the PlayBeat sales modules. Icons: heroicons v1 (MIT) bundled offline via `@iconify-json/*`.

## Modules

| Route | Module | Data |
| --- | --- | --- |
| `#/` | Sales Overview — revenue truth, metric tiles, targets gap, wallet inflows, MFD deal watch, stage bars | Snapshot + live chain scan |
| `#/payments` | Payments · USDT Verify — six-rule on-chain verification console + invoice ledger | Live (TronGrid → Tronscan) |
| `#/rail` | WhatsApp Rail — worker status, password→token exchange, guarded send, fix guide | Live (worker API) |
| `#/crm` | CRM Leads — 84 leads, search/stage/country/score filters, detail modal with sourced notes | Snapshot 2026-11-30 |
| `#/invoices` | Invoices — $9,500.00 offered, USDT payment policy | Snapshot |
| `#/outreach` | Outreach Log — 36 entries (29 SENT / 7 BOUNCED), honest bounce history | Snapshot |

## Honest-by-design rules (unchanged)

- **Verified sale** = real client payment in USDT TRC-20 (official contract
  `TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t`) to the official wallet
  `TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59`, exact-to-the-cent match against an issued invoice
  (±$0.005), **≥ 15 solidified confirmations**, explorer hash as the only proof.
- Until that passes, **verified revenue is $0.00** — displayed as such on every screen.
- The 10 historical wallet inflows ($1,920.99 total) are the **owner's own deposits** and are
  labeled "unmatched (owner deposit)" — never counted as revenue.
- The panel's verify console is **advisory**; the official go signal stays the worker's
  `POST /api/payments/usdt/verify`.
- Outreach: daily cap 40–60 emails; drafts are never auto-sent — sends need owner-approved slots.
- The rail send button is hard-disabled unless the worker reports `connected: true`.

## Quickstart

```bash
npm install
npm run dev        # http://127.0.0.1:5173
npm run build      # dist/
npm run preview    # serve the production build
```

Sign in with the **same panel password as the MoonShine panel** (SHA-256 gate, see below).

## Configuration (`.env`)

```ini
# SHA-256 of the panel password (computed from the password file, no trailing newline)
VITE_PB_PASSWORD_SHA256=...

# Base URL of the PlayBeat worker (admin endpoints + official verify gate)
VITE_WORKER_BASE=https://playbeat.digital
```

Both values are non-secrets: the hash gates only this static UI, and the worker URL is public.
No worker tokens are embedded in the bundle — they are exchanged at runtime and kept in
`sessionStorage` per browser session, never displayed.

## Data wiring

- **Snapshot** (`src/data/*.json`, generated 2026-11-30 from the sales CRM + reports):
  84 leads (pipeline EV $299,540, score ≥60: 46), 2 invoices ($9,500.00 offered), 36 outreach
  log entries (29 SENT / 7 BOUNCED from the dispatch-1 history).
- **Live chain scan**: the Overview and Payments pages call TronGrid directly from the browser
  (Tronscan as fallback), with a 45s cache mirroring the server-side panels. Amount math uses
  BigInt — exact to the cent, round-half-up, same semantics as the PHP/TS implementations.
- **Worker rail**: called directly from the browser. The worker currently does not send CORS
  headers, so the rail page shows UNKNOWN with the explanation and a 4-step fix guide instead of
  faking a state. See `DEPLOY.md` for the remediation options.

## Panel gate — honest scope

Login is a **client-side UX lock** (SHA-256 compare + 12h `sessionStorage` session). It is not
server-side security. Keep the deployed panel on a private URL; all real secrets (rail token,
wallet keys, worker internals) live on the worker, not in this bundle.
