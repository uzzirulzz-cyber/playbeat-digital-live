# DEPLOY — PlayBeat Vue Panel

## What you are deploying

A fully static Vue 3 SPA (`dist/` after build). Hash routing (`#/...`) means **no server rewrite
rules are needed anywhere** — any static host works. `index.html` already sends
`noindex, nofollow`.

The MoonShine (Laravel) panel this replaces stays archived at
`download/playbeat-moonshine-admin.zip`; keep it if you want a server-side proxy for rail calls
(see "Rail CORS" below) — it needs PHP 8.4 and is documented in its own `DEPLOY.md`.

## Build once, then deploy

```bash
npm install
# fill .env first (see README): VITE_PB_PASSWORD_SHA256 + VITE_WORKER_BASE
npm run build
```

The zip ships with a prebuilt `dist/` — you can deploy that folder as-is, or rebuild.

### Option A — Cloudflare Pages

1. Dashboard → Pages → Create project → **Direct upload** → drop the `dist/` folder.
2. Custom domain if wanted. No build settings needed (prebuilt).

### Option B — Any static host / Nginx

```nginx
server {
  listen 443 ssl;
  server_name panel.playbeat.digital;   # your private panel host
  root /var/www/playbeat-vue-admin/dist;
  index index.html;
  location / { try_files $uri $uri/ /index.html; }   # hash router makes this optional
}
```

### Option C — Local machine

```bash
npm run preview     # serves dist/ on http://127.0.0.1:4173
```

## Environment values

| Var | Meaning | Notes |
| --- | --- | --- |
| `VITE_PB_PASSWORD_SHA256` | SHA-256 of the panel password | Same password as the MoonShine panel. Recompute with: `printf '%s' 'PASSWORD' \| sha256sum`. Values are baked into the bundle at build time — rebuild after changing. |
| `VITE_WORKER_BASE` | Worker base URL | Default `https://playbeat.digital`. |

**Security honesty:** the login gate is client-side only (SHA-256 compare, 12h session in
`sessionStorage`). It stops casual eyes, not an attacker. Deploy on a private URL; the real
secrets stay on the worker. Nothing in the bundle can move money or send messages by itself —
the rail send is additionally disabled unless the worker reports the rail CONNECTED.

## Rail CORS (why the WhatsApp Rail shows UNKNOWN)

This panel calls the worker **directly from the browser**. The worker does not currently send
CORS headers, so browsers block those calls; the panel reports UNKNOWN instead of guessing.

Fix options, pick one:

1. **Add CORS to the worker** — in the worker's response for
   `/api/admin/*`, add:
   ```js
   headers: {
     'Access-Control-Allow-Origin': 'https://panel.playbeat.digital', // your panel origin
     'Access-Control-Allow-Headers': 'Content-Type, Authorization',
     'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
   }
   ```
   (and answer `OPTIONS` preflights with 204 + the same headers).
2. **Same-origin proxy** — serve the panel behind the same domain as a small reverse proxy that
   forwards `/api/admin/*` to the worker (no CORS involved).
3. **Use the archived MoonShine panel** for rail control — it proxies server-side and is
   unaffected by browser CORS.

Until one of these is in place, the rail page honestly shows UNKNOWN and keeps the send button
locked. Everything else (Overview, USDT verify console, CRM, Invoices, Outreach) works fully —
chain APIs (TronGrid / Tronscan) already send `Access-Control-Allow-Origin: *`.

## Refreshing the snapshot

The snapshot mirrors the sales CRM as of **2026-11-30**. To refresh:
`src/data/leads.json`, `src/data/invoices.json`, `src/data/outreach.json` (same shapes as
`moonshine-admin/database/seeders/data/*.json`), then `npm run build` and redeploy. Sidebar
stats, pipeline EV and badges recompute automatically.

## Post-deploy checks

- [ ] Login screen rejects a wrong password; correct password opens `#/`
- [ ] Overview shows `$0.00` verified revenue and inflows marked "unmatched (owner deposit)"
- [ ] Payments console: verify the known owner deposit hash → `NOT A VERIFIED SALE` (4 PASS,
      amount-match FAIL)
- [ ] Rail shows UNKNOWN (until CORS is fixed) and send stays disabled
- [ ] CRM search "MFD" → PB-L-0051, follow-up 2026-12-02
- [ ] Mobile 390×844: floating toggle opens the sidebar
- [ ] Browser console: zero errors, zero warnings
