# Storefront — PlayBeat Premium CSS layer (applied & live 2026-11-28)

Owner instruction: "apply the css update store front and admin panel". The
uploaded PlayBeat Premium package is scoped to the admin panel only, so the
storefront received the same visual DIRECTION as an appended, clearly-marked
CSS layer — the original design remains recoverable by deleting the block.

## What changed on the storefront

Navy foundation kept. The defining change: the secondary **gold** accent
system was remapped to the Premium blue/cyan lighting.

| Element | Before | After (Premium) |
| --- | --- | --- |
| Accent token `--gold` / `--gold2` | `#ffc61a` / `#f5a800` | `#22d3ee` (cyan) / `#0ea5e9` — prices, section labels, trust icons, check circles, stat/feature icons, tag rules, hover states all follow |
| Primary button `.btn.gold` | gold gradient, dark text | blue→premium gradient `#2f7cf6→#2563eb→#1d4ed8`, white text, navy-tinted glow |
| Focus rings | gold outline | cyan `#22d3ee` outline |
| Hero globe dot texture | gold + blue dots | cyan-white + blue dots |
| CTA band | purple radial `#7a35ff` | cyan radial `#22d3ee` + deep navy blues |
| Font stack | Segoe UI first | Inter first (per Premium typography) |
| Feature tiles | 12px radius | 14px (Premium radius family) |
| `/privacy` + `/terms` | periwinkle links `#8fa8ff` | Premium cyan links `#38bdf8`/hover `#22d3ee`, cyan brand mark, navy gradient header band |

Marked in source as `/* PB-PREMIUM-STOREFRONT … */` immediately before
`</style>` on each page. Admin panel half of this instruction is recorded in
`PLAYBEAT_PREMIUM_THEME_STATUS.md`.

## Deploy & verification

- Worker `playbeat-digital`, version `3a6a66fd-93d4-4a98-9bf8-46ce0baeaa19`
  (deployed 2026-11-28).
- Source of truth: `pbwork/home-page.html`, `pbwork/privacy.html`,
  `pbwork/terms.html`, embedded in `pbwork/worker.final.js`. Script:
  `scripts/apply_storefront_premium_20261128.py` (idempotent).
- Live checks: all three pages HTTP 200 with the `PB-PREMIUM-STOREFRONT`
  marker and `#22d3ee` present; WhatsApp click-to-chat lines and the
  `sales@`/`support@`/`admin@` contact identities intact.
- Headless-Chromium computed-style check on `/`: `--gold` resolves `#22d3ee`,
  primary button renders `linear-gradient(135deg, rgb(47,124,246) …)` with
  white text, body font starts with Inter. Screenshot:
  `download/verify-storefront-premium.png`.

## Untouched on purpose

- Brand image assets (logo JPGs keep their yellow bolt — brand files, not CSS).
- Product tile accent colors (`--ac` per-product) and the SPA storefront at
  `/store`.
- No routes, APIs, pricing, or content changed; sales data and CRM untouched.
