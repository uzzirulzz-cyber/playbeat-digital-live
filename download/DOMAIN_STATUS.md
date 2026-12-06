# PlayBeat Domain Family - Status (2026-11-24)

| Domain | Site | Hosting | ads.txt | /privacy | /terms |
| --- | --- | --- | --- | --- | --- |
| playbeat.digital | Storefront (worker `playbeat-digital`) | this CF account | OK | OK (full policy, Meta-review-ready) | OK |
| playbeat.live | Free USA/NA live TV (worker `playbeat-live-edge`) | this CF account | OK | **OK (deployed 2026-11-24)** | **OK (deployed)** |
| playbeatarena.asia | Live cricket / Pakistani & Indian dramas / Asian TV | NOT in this CF account (serves via www., Cloudflare elsewhere) | OK | 404 - files prepared | 404 - files prepared |
| playbeatdigital.world | Free Arabic & Middle East live TV | NOT in this CF account (serves via www., Cloudflare elsewhere) | OK | 404 - files prepared | 404 - files prepared |

All four domains carry the correct ads.txt line for publisher
`pub-9777611286139666`. The privacy policies for live/arena/world include the
Google AdSense third-party ad-cookie disclosure required by AdSense program
policies (DART cookie + opt-out links).

## What was changed on 2026-11-24

- `playbeat-live-edge` worker redeployed (deployment `f48a11bd...`): now serves
  standalone `/privacy` and `/terms` pages before proxying to origin; AdSense
  head injection and the `ORIGIN` service binding are unchanged and verified.
  Contact used: `playbeattv_admin@proton.me` (the email published on the live site).

## To make playbeatarena.asia / playbeatdigital.world compliant

Ready-to-serve files are in `download/`:

- `privacy-playbeatarena-asia.html`, `terms-playbeatarena-asia.html`
- `privacy-playbeatdigital-world.html`, `terms-playbeatdigital-world.html`

Pick whichever is easier:

1. **Move both zones into this Cloudflare account** (Add site → change
   nameservers at the registrar). Tell the assistant once active - the same
   edge-worker pattern as playbeat-live can be attached in minutes, including
   the AdSense script injection.
2. **Keep current hosting**: add the HTML files as static routes
   (`/privacy`, `/terms`) in those sites' own hosting/repo, and add
   "Privacy" + "Terms" links to their navigation.

Note: the arena/world policies reuse the `playbeattv_admin@proton.me` contact
from playbeat.live (same operator family). If each brand has its own support
inbox, update the email line in the HTML files.
