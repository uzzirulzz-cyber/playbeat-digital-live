# Outbound sender channel — APPROVED & APPLIED (2026-11-28)

Owner decision (IM, 2026-11-28): the outbound sender channel is the
**email domain** — i.e. PlayBeat's own domain, sender identity
**`sales@playbeat.digital`**. LinkedIn and WhatsApp Business stay
unavailable for agent-driven outreach (they require the owner's personal
accounts; nothing on those platforms may be sent by the agent).

## Why email domain

| Consideration | Evidence |
| --- | --- |
| Only channel the agent can operate verifiably end-to-end | all 9 queued drafts are email-form first touches with compliance opt-out footers |
| Domain mail infrastructure already live | MX `mx1.spacemail.com` / `mx2.spacemail.com`, SPF `v=spf1 include:spf.spacemail.com ~all` (DNS queried 2026-11-28) |
| Consistent with mailboxes already published | privacy policy & terms publish `support@playbeat.digital` (general) and `admin@playbeat.digital` (privacy/security) |
| Deliverability / brand trust | recipients can verify sender domain ↔ live storefront at https://www.playbeat.digital/ |

`sales@playbeat.digital` is a NEW dedicated mailbox for B2B sales outreach.
It must be created in the SpaceMail account (owner action) before any
sending; replies land there and are checked each cycle once connected.

## Applied to the storefront (live, deployed 2026-11-28)

Worker `playbeat-digital`, version `11094d34-1bc2-446d-aaa1-47f7211c1063`:

| Location | Change |
| --- | --- |
| `https://www.playbeat.digital/` footer | Contact identity block: **Sales & partnerships: sales@playbeat.digital** · Support: support@playbeat.digital (footer Home link also fixed `#` → `/`) |
| `https://www.playbeat.digital/privacy` | Contact block now lists **Business inquiries and B2B outreach: sales@playbeat.digital** alongside the existing support/admin lines |
| Verified live | `/` HTTP 200 containing `sales@playbeat.digital` ×2 + contact marker; `/privacy` HTTP 200 containing the business-outreach line |

Source of truth: `pbwork/home-page.html`, `pbwork/privacy.html`, embedded
`HOME_PAGE_HTML` / `PRIVACY_HTML` in `pbwork/worker.final.js`. Build order:
`scripts/build_home_redesign.py` (only if the design is re-imported) →
`scripts/apply_sender_channel_20261128.py` (idempotent) → `wrangler deploy`.

## What this unblocks — and what is still pending

- **Unblocked:** channel decision (Mission & Overview sheet BLOCKED item 2
  resolved). All 9 drafts in `download/outreach-drafts/` are now marked
  READY TO SEND with the approved sender identity in the signature.
- **Still pending (honest status):** nothing has been sent. The agent has
  no SMTP transport in the sandbox. Dispatch requires either
  (a) SpaceMail SMTP credentials for `sales@playbeat.digital` wired into
  the integrations/worker (owner action), or (b) the owner sends the
  drafts manually and reports back, after which the agent logs
  `Contacted` + dates in the CRM and schedules follow-ups.
  Until then: leads stay `Researched`, daily revenue stays $0.00 by rule.
- Sending discipline on dispatch (per Outreach Playbook): contact order by
  score, per-domain volume caps, opt-out honored instantly, every send
  logged in the CRM the same day.

## Records updated 2026-11-28

- `download/outreach-drafts/README.md` — approval status + dispatch paths
- 9 draft files — signature gains `sales@playbeat.digital`, status rows updated
- `download/PlayBeat-Commercial-Catalog.xlsx` — Mission & Overview sheet, BLOCKED item 2 marked RESOLVED
- `download/sales-reports/report-2026-11-28.md` — owner-input addendum appended

---

# UPDATE (2026-11-28, later): WhatsApp Business number provided by owner

The owner sent the WhatsApp Business number **+92 334 107333** in chat on
2026-11-28. The paragraph above ("WhatsApp Business stays unavailable") is
**superseded for WhatsApp as a storefront contact channel**; the email domain
remains the outbound sender for the 9 first-touch drafts.

## Applied to the storefront (live, deployed 2026-11-28)

Worker `playbeat-digital`, version `71c96bac-d7b4-47be-ae5f-250cec0290c2`:

| Location | Change |
| --- | --- |
| `https://www.playbeat.digital/` footer | Contact identity block gains **WhatsApp Business: +92 334 107333** → click-to-chat `https://wa.me/92334107333` |
| `https://www.playbeat.digital/privacy` | §13 contact box gains the WhatsApp Business line |
| `https://www.playbeat.digital/terms` | §11 contact box gains the WhatsApp Business line |
| Verified live | all three pages HTTP 200, each containing `wa.me/92334107333` + `+92 334 107333` (checked 2026-11-28) |

Source of truth: `pbwork/home-page.html`, `pbwork/privacy.html`,
`pbwork/terms.html`, embedded `HOME_PAGE_HTML` / `PRIVACY_HTML` /
`TERMS_HTML` in `pbwork/worker.final.js`. Script:
`scripts/apply_whatsapp_channel_20261128.py` (idempotent).

## Number-format honesty note (no digit invented)

The number as given — `+92 334 107333` (11 digits total) — is **one digit
short** of the standard Pakistani mobile international format
(`+92 3XX XXXXXXX` = 12 digits, e.g. `+92 334 107333X`). It was applied
**verbatim, exactly as the owner typed it**; the agent cannot know the
missing digit and will not guess one. If the wa.me chat link does not open a
conversation, the full 12-digit number must be confirmed in the owner's
WhatsApp Business app (Settings → Business Profile → phone number) and
re-applied here.

## What this channel is — and is not

- **Is:** the storefront's inbound click-to-chat contact channel — visitors
  can start a WhatsApp conversation with the owner; the terms page already
  described WhatsApp Business as a support channel, now it has a real number.
- **Is not (yet):** an agent outbound transport. Nothing is sent by the agent
  on WhatsApp. To wire it into the admin panel integrations, the owner needs
  the Meta WhatsApp Business API setup: Phone Number ID (Meta App Dashboard →
  WhatsApp → API Setup) plus a token with `whatsapp_business_messaging`; the
  worker already probes `waPhoneNumberId` directly (`scripts/patch_worker_whatsapp.py`).
  The phone number alone does not activate that API path, and the agent will
  not claim otherwise.

## Records updated (this update)

- `download/outreach-drafts/README.md` — WhatsApp Business added as approved inbound contact channel
- `download/PlayBeat-Commercial-Catalog.xlsx` — Mission & Overview C13 gains the WhatsApp update sentence
- `download/sales-reports/report-2026-11-28.md` — second owner-input addendum appended

---

# UPDATE 2 (2026-11-28, same day): numbers confirmed 12-digit — both applied

The owner replied with two numbers and the note "count digits 12 total".
Digit counts verified programmatically:

| Number as given | Total digits | After +92 | Valid +92 3XX XXXXXXX | wa.me link |
| --- | --- | --- | --- | --- |
| +92 319 9980011 | 12 | 10 | yes | `https://wa.me/923199980011` |
| +92 334 1079333 | 12 | 10 | yes | `https://wa.me/923341079333` |
| *(old)* +92 334 107333 | 11 | 9 | no — **removed** | — |

`+92 334 1079333` is the corrected version of the 11-digit number applied
earlier (missing digit recovered by the owner, not guessed by the agent).
The 11-digit placeholder was removed from every page and from the worker.

## Applied to the storefront (live, deployed 2026-11-28)

Worker `playbeat-digital`, version `b5bc907a-f29a-4b46-a8d2-48005b51e561`:

| Location | Change |
| --- | --- |
| `https://www.playbeat.digital/` footer | Two WhatsApp Business lines: **+92 319 9980011** and **+92 334 1079333**, each a click-to-chat link |
| `https://www.playbeat.digital/privacy` | §13 contact box: both lines |
| `https://www.playbeat.digital/terms` | §11 contact box: both lines |
| Verified live | all three pages HTTP 200, both wa.me links present ×1 each, old 11-digit number ×0 (checked 2026-11-28) |

Script: `scripts/apply_whatsapp_channel_20261128_v2.py` (idempotent; supersedes
the v1 single-number patch).

## Open point (not blocking, stated plainly)

The owner did not assign roles to the two numbers, so both are labeled plainly
"WhatsApp Business" in the order given — no sales/support split was invented.
If one number is not meant for the public storefront (or should be labeled,
e.g. "Sales" vs "Support"), the agent will adjust on instruction.

## Records updated (update 2)

- `download/outreach-drafts/README.md` — caveat replaced with the confirmed two-number state
- `download/PlayBeat-Commercial-Catalog.xlsx` — Mission & Overview C13 caveat replaced with confirmation
- `download/sales-reports/report-2026-11-28.md` — third owner-input addendum appended
