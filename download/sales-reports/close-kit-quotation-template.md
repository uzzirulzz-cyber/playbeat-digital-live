# Close-kit — quotation template & payment terms (PlayBeat Digital)

Reference sources: Outreach Playbook "Quotation / close" template + USDT Payment Policy
sheet, PlayBeat-Commercial-Catalog.xlsx (2026-11-26). Use this kit verbatim when a
prospect replies with buying intent; fill every bracket before sending. No quotation
goes out below a SKU floor; discounts obey the playbook caps.

## 1. Quotation template (send after a reply or demo)

Hello [Name],

Thank you for the session. Quotation:

- **Scope:** [SKU — tier, e.g. PB-SVC-CRM-SALES — Professional]
- **Deliverables:** [the catalog row's outcome + 3 main features, quoted exactly]
- **Price:** USD $[amount] (intl list $[list] − approved discount ≤ [tier cap]%)
- **Delivery:** [timeline from catalog, e.g. 3–4 weeks from kickoff]
- **Support:** [catalog terms, e.g. 90d defect fix + config help]
- **License:** commercial deployment rights; source code IP stays with PlayBeat unless
  separately authorized in writing (stated before payment, per policy).

**Payment (one network only):**
- **USDT (TRC-20 only)** to the official PlayBeat wallet
  `TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59`
  with the unique reference **PB-[YYYYMMDD]-[NNN]** — send exactly $[amount]
  to the cent so the on-chain transaction is identifiable.
- Or PayPal invoice on request.

Live rail config (published endpoint): https://playbeat.digital/api/payments/usdt/config
Explorer: https://tronscan.org/#/address/TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59

Confirm the transfer and we start delivery the moment the payment verifies on-chain
(15+ TRON confirmations, transaction status SUCCESS).

PlayBeat Digital · sales@playbeat.digital · playbeat.digital

## 2. Payment verification rules (what makes a sale "verified")

1. Explorer transaction hash is the ONLY accepted proof — screenshots and customer
   statements are never sufficient.
2. Token contract must be the official USDT TRC-20 contract
   `TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t` (checked on-chain, never assumed).
3. Recipient must equal the official wallet exactly; network TRON only — never quote
   ERC-20/BEP-20 to this address.
4. Value must equal the invoiced amount to the cent (no tolerance beyond network
   rounding, as agreed on the invoice).
5. Confirmation gate: transaction solidified on the TRON solidity node, 15+
   confirmations (policy minimum), status SUCCESS.
6. Official go signal: `GET /api/payments/usdt/verify?txid=<hash>&minAmount=<amount>`
   returns `verified: true` (admin session) — delivery starts only after this.
7. Record tx hash, amount, network, timestamp and USD equivalent in the CRM row and
   the daily report. Receipt + order registration go to the customer in writing.

## 3. On-chain watcher

`python3 scripts/usdt_watch_1129.py` — scans the wallet for confirmed USDT TRC-20
transfers, computes solidity confirmations, matches amounts against the invoice
ledger (`download/usdt-invoice-ledger.json`) and prints the verified-revenue truth
($0.00 unless a transfer clears every rule above). Deep-check a single transaction:
`python3 scripts/usdt_watch_1129.py <txid>`.

## 4. Discount guardrails (playbook, quoted exactly)

- Basic ≤ 10% · Professional ≤ 12% · Enterprise ≤ 15% — and never below the SKU floor.
- Beyond the cap: owner approval required.
- Objection reframes use catalog outcomes only; no invented client results.

## 5. Invoice ledger

Issued quotations are recorded in `download/usdt-invoice-ledger.json` with
`reference` (PB-YYYYMMDD-NNN), `leadId`, `sku`, `tier`, `amountUsd`, `issuedAt`,
`status` (offered | accepted | paid-verified | delivered). A payment only flips to
`paid-verified` after rule 6 above. Ledger starts empty: 0 invoices issued, revenue
$0.00 verified.
