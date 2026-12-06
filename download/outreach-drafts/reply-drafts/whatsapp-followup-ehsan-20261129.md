# WhatsApp follow-up — Muhammad Ehsan (MFD Solution Services) — 2026-11-29

Owner approved WhatsApp contact on 2026-11-29. **API rail status (verified live):**
Meta WhatsApp Cloud API is DOWN — stored tokens dead (error 190 session invalid / 2500 not active), live worker KV has `connected: False`, no WABA / Phone Number ID configured. No autonomous send possible; nothing was sent by the agent and no SENT status is recorded.

## Ready-to-send message (one click)

Open in WhatsApp (chat with +966 548 656146, message pre-filled): [wa.me/966548656146](https://wa.me/966548656146?text=Dear%20Mr.%20Ehsan%2C%20PlayBeat%20Digital%20here%20%28sales%40playbeat.digital%29.%20Following%20up%20on%20the%20formal%20quotation%20we%20emailed%20you%20earlier%20today%3A%20Package%20A%20gated%20client%20portal%20USD%206%2C400%20%28ref%20PB-20261129-001%29%20and%20Package%20B%20company%20website%20%2B%20admin%20CMS%20USD%203%2C100%20%28ref%20PB-20261129-002%29.%20Happy%20to%20walk%20you%20through%20the%20portal%20live%20for%2015%20minutes%20this%20week.%20And%20if%20a%20per-client%20white-label%20or%20monthly-retainer%20structure%20fits%20your%20vendor%20panel%20better%20than%20the%20one-time%20licenses%2C%20we%20can%20scope%20that%20on%20the%20same%20call.%20Thank%20you.%20playbeat.digital)

## Message text

> Dear Mr. Ehsan, PlayBeat Digital here (sales@playbeat.digital). Following up on the formal quotation we emailed you earlier today: Package A gated client portal USD 6,400 (ref PB-20261129-001) and Package B company website + admin CMS USD 3,100 (ref PB-20261129-002). Happy to walk you through the portal live for 15 minutes this week. And if a per-client white-label or monthly-retainer structure fits your vendor panel better than the one-time licenses, we can scope that on the same call. Thank you. playbeat.digital

## To re-enable the autonomous API rail (owner, ~5 min in Meta Business Suite)

1. Business Settings -> Users -> System users: create/select a system user, generate a token with **whatsapp_business_messaging** + **business_management** scopes (never expires if assets assigned).
2. Accounts -> WhatsApp accounts: assign the WABA to that system user.
3. WhatsApp Manager -> API Setup: copy the **Phone Number ID**.
4. PlayBeat admin panel -> Integrations > Meta: paste the token and the Phone Number ID (or PATCH /api/admin/meta/config). The worker's /api/admin/meta/whatsapp/send goes live immediately.

Truth note: this file documents a PREPARED handoff, not a sent message. Revenue basis unchanged: $0.00 until a ledger-matched USDT TRC-20 payment verifies on-chain.
