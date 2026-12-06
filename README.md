# PlayBeat Digital — Live Code Backup (2026-12-06)

Complete working snapshot of playbeat.digital (storefront + admin console + sales ops),
backed up after the 2026-12-06 live deployment:

- **Storefront worker** (`pbwork/worker.final.js` — deploy source; `pbwork/wrangler.jsonc`;
  `pbwork/dist/` — deployed static assets incl. the checkout-gate build).
  Live: Rapid Gateway (default rail, LIVE) · Manual rails · PayPal demo removed ·
  customer sign-up required to checkout (Firebase auth) · `/api/auth/*` session API.
- **Admin console** (`admin-next/` — Next.js static export; deploy target
  `pbwork/admin-worker/site/`). Material Kit 2 React theme applied as default;
  AdSense analytics embedded on the dashboard; Sales Agent daily-activity module;
  Google passwordless admin login (allowlist `pb:admin:allowlist:v1`).
- **Sales operations** (`download/` — CRM, outreach drafts, sales reports, catalog xlsx,
  invoice ledger; `scripts/` — all ops/watch/deploy scripts).
- Deploy notes: `download/CHECKOUT_LIVE_MATERIAL_KIT_ADMIN_2026-12-06.md`.

## Security
- All credentials/tokens are **excluded** from this repo (see `.gitignore`):
  Cloudflare/GitHub/Google/Firebase tokens, admin password, mailbox + R2 credentials.
  They live only in the sandbox `scripts/` (chmod 600) and Cloudflare secrets.
- The historical hardcoded `FALLBACK_ADMIN_PASSWORD` value is redacted in this
  snapshot (`FALLBACK_ADMIN_PASSWORD = ""`); the live worker authenticates via the
  `ADMIN_PASSWORD` secret.

## Deploy (from this snapshot)
```bash
# storefront worker + assets
cd pbwork && npx wrangler deploy          # uses pbwork/wrangler.jsonc (worker.final.js)
# admin site: build then deploy
cd admin-next && npm ci && npm run build  # → out/
cp -r out/* ../pbwork/admin-worker/site/ && cd ../pbwork/admin-worker && npx wrangler deploy
```
