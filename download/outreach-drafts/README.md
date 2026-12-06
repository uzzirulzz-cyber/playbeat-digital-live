# Outreach drafts queue — updated 2026-11-29 (16 SENT today: 7 d2 + 4 d3 + 5 d4 verified-published emails · 5 form/phone drafts queued)

All drafts follow the Outreach Playbook "First touch (email/LinkedIn)" template with brackets
adapted to verified public facts, plus a compliance opt-out footer (Playbook rule 3).

**STATUS: channel APPROVED by the owner 2026-11-28 — outbound sender = email domain,
sender identity `sales@playbeat.digital`.** Applied to the storefront 2026-11-28 (footer
contact block + privacy contact line, live on www.playbeat.digital). Domain mail
infrastructure verified live: MX `mx1/mx2.spacemail.com`, SPF `include:spf.spacemail.com`.

**DISPATCH ATTEMPTED 2026-11-29 — ALL 7 BOUNCED (DMARC). CORRECTION of the earlier '7 SENT' note.** Every message was accepted at submission by SpaceMail (mail.spacemail.com:465, TLS) but rejected asynchronously by the recipients: 550 5.7.26 / 5.7.509 — 'sending domain playbeat.digital does not pass DMARC verification'. Root cause is DNS, verified live 2026-11-29: SPF = 'v=spf1 -all' (no server authorized), DMARC = 'v=DMARC1; p=reject; sp=reject; adkim=s; aspf=s' (strict), DKIM selectors (default/s1/mail/spacemail) = empty 'p=' placeholders. Fix before any re-send:
1. In the SpaceMail admin, enable DKIM signing for playbeat.digital and publish the provided key at
   `<selector>._domainkey.playbeat.digital` (replacing the empty placeholder).
2. Update SPF to authorize SpaceMail's sending hosts (e.g. 'v=spf1 include:spf.spacemail.com ~all' —
   exact value per SpaceMail docs; also ask SpaceMail about a custom Return-Path/bounce domain, since
   their envelope-from sits on bounces.jellyfish.systems and aspf=s requires alignment).
3. The agent re-verifies DNS on request, then re-dispatches the same 7 drafts on the owner's go.
Do NOT relax the DMARC p=reject policy to work around this.

**2026-11-29, later:** owner re-supplied the SpaceMail server details (SMTP 465 SSL / 587
STARTTLS, IMAP 993, POP3 995). Transport re-verified live: SMTP AUTH OK (code 235), NO message
sent. DNS re-checked: SPF still `v=spf1 -all`, 9 DKIM selectors still empty placeholders, DMARC
still `p=reject` — **the re-send stays blocked**. Exact fix values confirmed from Spaceship's own
docs: SPF TXT @ = `v=spf1 include:spf.spacemail.com ~all`; DKIM TXT `spacemail._domainkey` =
unique key from Spaceship Advanced DNS; MX already correct. Inbox audit: 8 dispatch bounces +
1 owner-side test send ("hi" → crdixx@gmail.com, bounced 5.1.1, not an agent send) + 1 welcome;
zero replies. See report `sales-reports/report-2026-11-29.md` Addendum 3.

**DISPATCH 2 — 2026-11-29 ~05:05 UTC: DELIVERED.** The owner then fixed the DNS live in the
Cloudflare panel (SPF corrected to `v=spf1 include:spf.spacemail.com ~all`, DMARC published as
`v=DMARC1; p=none;`, MX confirmed; DKIM key value still pending — see below). A self-addressed
auth probe (sales@ → sales@, no lead touched) PROVED on SpaceMail's own authentication engine:
spf=pass (104.207.68.12 permitted), envelope Return-Path now `sales@playbeat.digital` (aligned —
SpaceMail fixed their side), DMARC evaluation pass under p=none; SpaceMail signs DKIM
d=playbeat.digital s=spacemail but the published key is still an empty placeholder ('key
revoked') — quality issue, not an acceptance blocker. On the owner's go, the same 7 drafts were
re-sent in the same order: **7/7 accepted, 0 failed; 0 bounces at 1 min and 5 min after send
(dispatch 1 produced all 7 rejections in <36 s)**. CRM: 7 leads → `Contacted`, follow-up 1 due
2026-12-03. One autoresponder acknowledgment received from Discovery Summer (Auto-Submitted:
auto-replied) — delivery proof, NOT counted as a human reply. Remaining quality item: paste the
real DKIM key from the SpaceMail admin into `spacemail._domainkey.playbeat.digital` (replacing
the empty wildcard placeholder), then DMARC can be tightened to p=quarantine/reject.
Message-IDs in the sent-log 'DISPATCH 2' table; full story in report Addendum 4.

**DISPATCH 3 — 2026-11-29 ~05:37 UTC: 4 NEW first-touches accepted.** Widening the funnel on the
owner's revenue push: fresh drafts for PB-L-0047 CFE Marketing Services (66, LEAD-AUTO), PB-L-0048
Williams Luxury Homes (65, RE-PORTAL), PB-L-0049 DevsData (62, LEAD-AUTO), PB-L-0022 REN Real
Estate (61, RE-PORTAL) — all fact-based with sourced fact bases, sent in the same verified
transport. **4/4 accepted, 0 bounces.** Daily outreach volume now 11 (cap 40–60; kept deliberately
low for a fresh domain whose DKIM key is still unpublished). Pipeline: 11 `Contacted`, 46
`Researched`; follow-up 1 for all 11 due 2026-12-03. Message-IDs in the sent-log 'DISPATCH 3'
table; report Addendum 5.

Prior addendum text: The owner removed the email blocker and supplied the SpaceMail
SMTP connection for `sales@playbeat.digital` (host mail.spacemail.com:465 TLS / 587 STARTTLS).
The agent authenticated (code 235) and submitted the 7 email-reachable drafts on 2026-11-29 —
message-IDs in `sent-log-2026-11-29.md` — but ALL SEVEN BOUNCED at the recipients (DMARC, see above):
**0 delivered, 0 people reached.** CRM rows were reverted to `Researched`.
Signature used: 'PlayBeat Digital · sales@playbeat.digital · playbeat.digital' — the owner
supplied no personal sender name, so no person is named; draft files keep the `[Owner name]`
placeholder. Compliance note for the owner: playbeat.digital publishes no physical postal
address yet (CAN-SPAM requires one for commercial email) — add it before the next dispatch;
and rotate the mailbox password after the outreach period since it passed through chat.

**DISPATCH 4 — 2026-11-29 ~06:49 UTC: 5 first-touches accepted, all recipients verified-published emails.**
Addendum 5 had concluded "all remaining high-scored leads are form/phone-channel only" — live research
disproved that: direct site fetches today published real inboxes for five of them. Recipients verified
2026-11-29: enquiries@londondoctorsclinic.co.uk + info@ on the /contact/ page (fetched) · info@skola.co.uk
on the homepage (fetched) · info@mfd-services.com on the contact page (fetched; earlier truncated record
completed) · home@dijones.com.au published on site (CRM 2026-11-25) · enquiry@amaaudit.com on
amaaudit.com (fetched; the CRM's earlier "Info@amaudit.com" corrected as a recording typo — domain
mismatch caught before sending). **5/5 accepted by SpaceMail SMTP 465, 0 failed; inbox audit minutes
later: 0 bounces** (dispatch-1's rejections had all arrived <1 min). Daily volume now 16 (cap 40–60).
Pipeline: 16 `Contacted`, 41 `Researched`; follow-up 1 for all 16 due 2026-12-03. Message-IDs in the
sent-log 'DISPATCH 4' table; report Addendum 6.

Pipeline truth after dispatch 4 + reply 1: **15 leads `Contacted` (7 delivered d2 + 4 accepted d3 + 4 accepted d4,
2026-11-29), 1 `Qualified` (PB-L-0051 MFD Services — CEO replied and requested a formal quotation; quotation sent same
hour, ledger refs PB-20261129-001/002), 41 `Researched`**.
The 5 form/phone-channel drafts (White & Co, Living Learning English, Blue Guardian, Keystone
Tutors, Growth Rhino) remain NOT SENT — website forms are not an automated agent channel; they
need manual form submission or owner send.

## Queue (16 SENT 2026-11-29: 7 d2 + 4 d3 + 5 d4 · 1 REPLIED-QUOTED · 5 form/phone queued, in contact order)

| # | Lead | Score | Due | Channel | SKU | Draft file |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | PB-L-0001 · BARNES Dubai | 72 | **SENT (dispatch 2) 2026-11-29** | info.dubai@barnes-international.com | PB-SVC-RE-PORTAL / RE-MAPS | `2026-11-25_PB-L-0001_BARNES-Dubai_first-touch.md` |
| 2 | PB-L-0002 · White & Co Real Estate | 68 | 2026-11-25 (overdue) | Website contact + LinkedIn | PB-SVC-RE-PORTAL | `2026-11-25_PB-L-0002_White-and-Co-Real-Estate_first-touch.md` |
| 3 | PB-L-0003 · Living Learning English | 64 | 2026-11-26 (overdue) | Website enquiry form | PB-SVC-EDU-LMS | `2026-11-25_PB-L-0003_Living-Learning-English_first-touch.md` |
| 4 | PB-L-0005 · Provident Estate | 70 | **SENT (dispatch 2) 2026-11-29** | info@providentestate.com | PB-SVC-RE-PORTAL | `2026-11-27_PB-L-0005_Provident-Estate_first-touch.md` |
| 5 | PB-L-0012 · Digital Nexa | 66 | **SENT (dispatch 2) 2026-11-29** | support@digitalnexa.com | PB-SVC-LEAD-AUTO | `2026-11-27_PB-L-0012_Digital-Nexa_first-touch.md` |
| 6 | PB-L-0009 · Discovery Summer | 65 | **SENT (dispatch 2) 2026-11-29** | info@discoverysummer.com | PB-SVC-EDU-LMS | `2026-11-27_PB-L-0009_Discovery-Summer_first-touch.md` |
| 7 | PB-L-0019 · Blue Guardian | 67 | 2026-11-28 | Website contact page / live chat | PB-SVC-FIN-ASSET | `2026-11-28_PB-L-0019_Blue-Guardian_first-touch.md` |
| 8 | PB-L-0020 · Keystone Tutors | 64 | 2026-11-28 | "Request a Tutor" form / phone | PB-SVC-CRM-SALES | `2026-11-28_PB-L-0020_Keystone-Tutors_first-touch.md` |
| 9 | PB-L-0023 · Leads Dubai | 63 | **SENT (dispatch 2) 2026-11-29** | leads@leadsdubai.com | PB-SVC-LEAD-AUTO | `2026-11-28_PB-L-0023_Leads-Dubai_first-touch.md` |
| 10 | PB-L-0032 · Funded Trading Plus | 70 | **SENT (dispatch 2) 2026-11-29** | info@fundedtradingplus.com (CEO line simon@ also published) | PB-SVC-FIN-ASSET | `2026-11-29_PB-L-0032_Funded-Trading-Plus_first-touch.md` |
| 11 | PB-L-0013 · Growth Rhino | 67 | 2026-11-26 (overdue) | growthrhino.com "Book a call" | PB-SVC-LEAD-AUTO | `2026-11-29_PB-L-0013_Growth-Rhino_first-touch.md` |
| 12 | PB-L-0033 · IBT | 63 | **SENT (dispatch 2) 2026-11-29** | info@ibt.global | PB-SVC-CRM-OMNI | `2026-11-29_PB-L-0033_IBT_first-touch.md` |
| 13 | PB-L-0047 · CFE Marketing Services | 66 | **SENT (dispatch 3) 2026-11-29** | jason@cfemarketingservices.com | PB-SVC-LEAD-AUTO | `2026-11-29_PB-L-0047_CFE-Marketing-Services_first-touch.md` |
| 14 | PB-L-0048 · Williams Luxury Homes | 65 | **SENT (dispatch 3) 2026-11-29** | aaron@aaronauxier.com | PB-SVC-RE-PORTAL | `2026-11-29_PB-L-0048_Williams-Luxury-Homes_first-touch.md` |
| 15 | PB-L-0049 · DevsData | 62 | **SENT (dispatch 3) 2026-11-29** | manchester@devsdata.com | PB-SVC-LEAD-AUTO | `2026-11-29_PB-L-0049_DevsData_first-touch.md` |
| 16 | PB-L-0022 · REN Real Estate | 61 | **SENT (dispatch 3) 2026-11-29** | info@ren-properties.com | PB-SVC-RE-PORTAL | `2026-11-29_PB-L-0022_REN-Real-Estate_first-touch.md` |
| 17 | PB-L-0018 · London Doctors Clinic | 63 | **SENT (dispatch 4) 2026-11-29** | enquiries@londondoctorsclinic.co.uk (info@ also published) | PB-SVC-CRM-SALES | `2026-11-29_PB-L-0018_London-Doctors-Clinic_first-touch.md` |
| 18 | PB-L-0010 · SKOLA | 62 | **SENT (dispatch 4) 2026-11-29** | info@skola.co.uk | PB-SVC-EDU-LMS | `2026-11-29_PB-L-0010_SKOLA_first-touch.md` |
| 19 | PB-L-0051 · MFD Services | 60 | **SENT (dispatch 4) → REPLIED — Qualified; quotation sent (refs PB-20261129-001/002)** | info@mfd-services.com (CEO ehsan@finsoulnetwork.com replied) | PB-SVC-BW-PORTAL | `2026-11-29_PB-L-0051_MFD-Services_first-touch.md` |
| 20 | PB-L-0034 · DJ Jones Real Estate | 59 | **SENT (dispatch 4) 2026-11-29** | home@dijones.com.au | PB-SVC-RE-PORTAL | `2026-11-29_PB-L-0034_DJ-Jones-Real-Estate_first-touch.md` |
| 21 | PB-L-0017 · AMA Global Auditing | 58 | **SENT (dispatch 4) 2026-11-29** | enquiry@amaaudit.com | PB-SVC-BW-CMS | `2026-11-29_PB-L-0017_AMA-Global-Auditing_first-touch.md` |

Selection rule applied each cycle: "3 highest-scored leads due for contact" (overdue or due today, no draft yet).
2026-11-25 cycle drafted #1–#3 · 2026-11-27 cycle #4–#6 · 2026-11-28 cycle #7–#9 · 2026-11-29 cycle #10–#12 · 2026-11-29 revenue-push cycle #13–#16 · 2026-11-29 verified-email research cycle #17–#21 (recipients proven published on-site before sending).
2026-11-29 scores reflect same-day re-verification: PB-L-0032 re-scored 66→70 (CEO email published on the Trustpilot
profile) and PB-L-0013 re-scored 64→67 (leadership named on site) — bases documented in the CRM notes. The third
slot had a three-way tie at 63 (IBT / Elevate / London Doctors): IBT was drafted per the 2026-11-28 report's committed
priority #2, which named IBT explicitly. Facts for #10–#12 re-verified
2026-11-29 (see fact bases inside each draft; FTP's retired Trustpilot-rating claim documented there too).

Next to draft (highest-scored due without drafts): PB-L-0016 Elevate Accounting &
Auditing (63, due 11-26; site returns 403 to the agent's fetcher — email still unverified, do NOT send
without proof) · PB-L-0008 British Summer School (62) · PB-L-0050 Private GP Services (61, due 11-30) ·
PB-L-0004 Wimbledon School of English (61) · PB-L-0007 The London School of English (61) ·
PB-L-0021 Masterpiece Property (61). All need a published email verified on-site first (the Addendum-5
"form/phone-only" conclusion was wrong for 5 of 9 leads — direct fetches found inboxes; the same method
applies to the remainder).

Placeholders left intentionally (owner must fill): `[Owner name]` in every draft; addressee
personal names where none is published (sites publish team/inbox addresses only).

---

## 2026-11-29 EVENING CYCLE — 14 new leads researched (PB-L-0058 → PB-L-0071, EV $49,500 at list prices)

| # | Lead | Score | Contact due | Channel (verification state) | SKU | Draft |
| --- | --- | --- | --- | --- | --- | --- |
| 22 | PB-L-0058 · Metropolitan Premium Properties | 72 | 2026-11-30 | site contact form (email unverified) | PB-SVC-RE-MAPS | 2026-11-29_PB-L-0058_Metropolitan-Premium-Properties_first-touch.md |
| 23 | PB-L-0059 · Summer Boarding Courses (SBC) | 72 | 2026-11-30 | info@summerboardingcourses.co.uk (verified on-site) | PB-SVC-EDU-WEB | 2026-11-29_PB-L-0059_Summer-Boarding-Courses_first-touch.md |
| 24 | PB-L-0060 · Keller Williams Saudi Arabia | 68 | 2026-11-30 | site contact form (email unverified) | PB-SVC-CRM-SALES | 2026-11-29_PB-L-0060_KW-Saudi-Arabia_first-touch.md |
| 25 | PB-L-0061 · AIM Auditing | 66 | 2026-12-01 | site contact form (email unverified) | PB-SVC-BW-PORTAL | — |
| 26 | PB-L-0062 · Velocity MENA | 65 | 2026-12-01 | site contact form (email unverified) | PB-SVC-LEAD-AUTO | — |
| 27 | PB-L-0063 · St Giles International | 62 | 2026-12-01 | site contact form (email unverified) | PB-SVC-EDU-WEB | — |
| 28 | PB-L-0064 · Business Setup Worldwide Services (BSW) | 62 | 2026-12-01 | site contact form (email unverified) | PB-SVC-CRM-SALES | — |
| 29 | PB-L-0065 · samedaydoctor | 60 | 2026-12-01 | site contact form (email unverified) | PB-SVC-CRM-SALES | — |
| 30 | PB-L-0066 · The London General Practice | 60 | 2026-12-02 | site contact form (email unverified) | PB-SVC-CRM-SALES | — |
| 31 | PB-L-0067 · D&B Properties | 60 | 2026-12-02 | site contact form (email unverified) | PB-SVC-RE-PORTAL | — |
| 32 | PB-L-0068 · Sultan Middle East Real Estate | 58 | 2026-12-02 | site contact form (email unverified) | PB-SVC-RE-PORTAL | — |
| 33 | PB-L-0069 · ConnectLead | 58 | 2026-12-02 | site contact form (email unverified) | PB-SVC-LEAD-DASH | — |
| 34 | PB-L-0070 · Freightworks | 56 | 2026-12-02 | phone published; email unverified | PB-SVC-CRM-DASH | — |
| 35 | PB-L-0071 · Leadee | 54 | 2026-12-02 | site contact form (email unverified) | PB-SVC-LEAD-DASH | — |

Cycle rule applied: drafted the **3 highest-scored leads due for contact** after the append — PB-L-0058 (72), PB-L-0059 (72), PB-L-0060 (68). PB-L-0059's inbox is verified on-site; PB-L-0058 and PB-L-0060 are HOLD (no published email seen: Cloudflare-gated contact page / timeout — do NOT send until a published inbox is verified).

Next to draft (highest-scored due without drafts, carried from 2026-11-29 morning): PB-L-0016 Elevate Accounting & Auditing (63; site 403 to agent fetcher — email still unverified, retry with different method) · PB-L-0008 British Summer School (62) · PB-L-0004 Wimbledon School of English (61) · PB-L-0007 The London School of English (61) · PB-L-0021 Masterpiece Property (61) · PB-L-0050 Private GP Services (61, due 11-30). All need a published inbox verified on-site first.

---

## 2026-11-30 CYCLE — 13 new leads researched (PB-L-0072 → PB-L-0084, EV $48,350 at intl list prices) — cycle executed 2026-12-01 00:00 +08

| # | Lead | Score | Contact due | Channel (verification state) | SKU | Draft |
| --- | --- | --- | --- | --- | --- | --- |
| 36 | PB-L-0072 · Matrix Education | 71 | 2026-12-01 | info@matrix.edu.au (verified on-site 2026-12-01) | PB-SVC-CRM-SALES | 2026-11-30_PB-L-0072_Matrix-Education_first-touch.md |
| 37 | PB-L-0073 · PROTRAINING | 69 | 2026-12-01 | marketing@protraining.net (verified on-site 2026-12-01) | PB-SVC-EDU-LMS | 2026-11-30_PB-L-0073_PROTRAINING_first-touch.md |
| 38 | PB-L-0074 · FIRE Saudi | 68 | 2026-12-01 | info@fire-saudi.com (verified on-site 2026-12-01) | PB-SVC-RE-PORTAL | 2026-11-30_PB-L-0074_FIRE-Saudi_first-touch.md |
| 39 | PB-L-0075 · Martal Group | 65 | 2026-12-02 | site contact form (email unverified) | PB-SVC-LEAD-AUTO | — |
| 40 | PB-L-0076 · Titanium Tutors | 63 | 2026-12-02 | site contact form (email unverified) | PB-SVC-CRM-SALES | — |
| 41 | PB-L-0077 · The Private GP | 63 | 2026-12-02 | site contact form (email unverified) | PB-SVC-CRM-SALES | — |
| 42 | PB-L-0078 · Edu-Kingdom College | 63 | 2026-12-02 | site contact / assessment booking (email unverified) | PB-SVC-CRM-SALES | — |
| 43 | PB-L-0079 · Cervera Real Estate | 62 | 2026-12-02 | site contact form (email unverified) | PB-SVC-CRM-SALES | — |
| 44 | PB-L-0080 · Amaal Real Estate Brokerage | 61 | 2026-12-02 | site inquiry form (email unverified) | PB-SVC-RE-PORTAL | — |
| 45 | PB-L-0081 · Ignite Training | 60 | 2026-12-02 | site contact form (email unverified) | PB-SVC-EDU-LMS | — |
| 46 | PB-L-0082 · myGP Clinic | 60 | 2026-12-02 | site contact / registration flow (email unverified) | PB-SVC-CRM-SALES | — |
| 47 | PB-L-0083 · XCORE Freight | 56 | 2026-12-02 | site contact form (email unverified) | PB-SVC-CRM-DASH | — |
| 48 | PB-L-0084 · Earthpk | 52 | 2026-12-02 | site contact (email unverified) | PB-SVC-RE-PORTAL | — |

Cycle rule applied: drafted the **3 highest-scored leads due for contact** after the append — PB-L-0072 Matrix Education (71), PB-L-0073 PROTRAINING (69), PB-L-0074 FIRE Saudi (68). All three recipient inboxes verified published on-site this cycle (2026-12-01 fetches) → READY TO SEND on owner approval; **nothing was sent in this cycle**.

Next to draft (highest-scored due without drafts, after 2026-12-01): PB-L-0061 AIM Auditing (66, due 12-01) · PB-L-0062 Velocity MENA (65, due 12-01) · PB-L-0063 St Giles International (62, due 12-01) · PB-L-0064 BSW (62, due 12-01) · PB-L-0016 Elevate Accounting & Auditing (63, overdue — site 403 to agent fetcher, retry with different method) · PB-L-0008 British Summer School (62, overdue) · PB-L-0050 Private GP Services (61, overdue). All need a published inbox verified on-site first.

---

## 2026-12-01 DISPATCH 5 — owner-approved send of the 4 READY drafts

PB-L-0059 SBC (72) · PB-L-0072 Matrix Education (71) · PB-L-0073 PROTRAINING (69) · PB-L-0074 FIRE Saudi (68) — all inboxes verified on-site before send; Message-IDs and bounce watch in sent-log-2026-12-01.md. Next to draft (due 12-01, no drafts): PB-L-0061 AIM Auditing (66), PB-L-0062 Velocity MENA (65), PB-L-0063 St Giles (62), PB-L-0064 BSW (62) + overdue PB-L-0016/0008/0050 — inbox verification first.
