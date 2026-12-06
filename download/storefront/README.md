# PlayBeat Digital storefront — build notes

Generated 2026-12-02 by `scripts/build_storefront_1202.py` from the Commercial Catalog sheet of
`download/PlayBeat-Commercial-Catalog.xlsx` (44 products, 11 families). No product, price or term was invented —
every value traces to that catalog.

## Files
- `index.html` — the storefront. Single self-contained file (no external assets): all 44 products, category
  navigation, live search, per-product detail dialogs, per-product deep links (`#SKU`), and a
  "Request quote" mailto on every card.
- `product-links.md` — every product link as a table (canonical base `https://playbeat.digital/services/`).
- `product-links.csv` — machine-readable: sku, product, category, tier, price shown, delivery, product link,
  mailto subject.

## Publishing
1. Host `index.html` anywhere static (Cloudflare Pages / Vercel / Nginx). Recommended: mount it as the
   `/services` page of playbeat.digital so the canonical links in `product-links.md` resolve as-is.
2. If hosted at another URL, keep the `#SKU` anchors and update the link base in `product-links.md` / `.csv`.
3. Nothing needs to be configured server-side; ordering flows into sales@playbeat.digital.

## Ordering flow (truth rules baked into the page)
- Quotation-based ordering only: storefront cards never collect payment directly.
- Each order is quoted and invoiced with a unique reference `PB-YYYYMMDD-NNN`, registered in
  `download/usdt-invoice-ledger.json` at the moment the invoice is issued. The storefront does NOT
  pre-allocate references.
- Payment per invoice: USDT TRC-20 (official wallet stated on the invoice, contract
  `TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t`), exact amount match to the cent, or PayPal / bank transfer where the
  invoice allows it (as per each product's catalog purchase instructions).
- Delivery starts only after on-chain verification: 15+ TRON confirmations matched to the invoice reference;
  explorer hash is the only proof. Official delivery go signal remains the worker's
  `POST /api/payments/usdt/verify`.

## Internal pricing guardrails (NOT published on the storefront)
- Negotiation floors (`Min acceptable USD`) and discount caps stay in the catalog / Outreach Playbook. The
  storefront and link files show public display prices only.
- White-label licences (PB-WL-*) have no storefront list price in the catalog, so they display
  "Custom quote" with the international licence list price as reference.
