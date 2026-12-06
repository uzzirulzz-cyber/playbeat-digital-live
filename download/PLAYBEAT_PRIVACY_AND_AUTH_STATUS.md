# PlayBeat Network - Privacy & Auth Status (2026-11-24)

## 1. Domain status after this round

| Domain | Privacy page | ads.txt | Status |
| --- | --- | --- | --- |
| playbeat.digital | `/privacy` - full policy live (worker-rendered) | OK | DONE - Meta resubmit ready |
| playbeat.live | `/privacy` + `/terms` live (playbeat-live-edge worker) | OK | DONE |
| playbeatarena.asia | `/privacy-policy` exists but **claims "no ads/no cookies" while serving AdSense ads** | OK | FIXED FILE READY |
| playbeatdigital.world | same flaw as above (plus Arabic audience) | OK | FIXED FILE READY |
| playbeatarena.online (Arena Europe) | same flaw found during sweep | OK | FIXED FILE READY |

## 2. The critical fix: AdSense disclosure on the Next.js sites

The existing privacy policies on the three directory sites say:

> "No advertising cookies, pixels or third-party ad networks" / "we do not
> use cookies or advertising identifiers"

while all three sites actually serve **Google AdSense ads (pub-9777611286139666)**
and publish ads.txt. This contradiction violates AdSense program policies and
can get the accounts limited or disabled. Replacement files (keep every true
statement from the old pages - no accounts, localStorage, iptv-org, Vercel -
and add the Google-required advertising section):

- `privacy-playbeatarena-asia.html`
- `privacy-playbeatdigital-world.html` (includes a short Arabic summary box)
- `privacy-playbeatarena-online.html` (Arena Europe)

Each file contains the AdSense-mandated elements: third-party vendor Google,
DoubleClick DART cookie, opt-out links (adssettings.google.com and
aboutads.info/choices), and policies.google.com/technologies/ads.

### Deploy (per site, your Next.js app on Vercel)

1. Replace the content of the existing `/privacy-policy` page with the body of
   the matching HTML file (or serve the file as-is at that route).
2. Update the "Last updated" flow to November 24, 2026 (already in the files).
3. The old footer badge "No tracking" now contradicts the ads - change it to
   something like "Ads keep it free" on each site.
4. If "Playbeat TV Global" (Worldwide hub) lives on another domain, apply the
   same file with its brand name - it was not reachable from this sandbox.

## 3. Google API key round ("or auth")

- The provided key is valid; it belongs to project `playbeat-507718`
  (number 901064982488) - the same project as the OAuth web client.
- The AdSense Management API itself rejects API keys by design
  ("API keys are not supported by this API"), so the key cannot be wired into
  the worker - there is no Google call in it that a key can serve.
- The 9 APIs listed alongside (Analytics Hub, App Hub, App Optimize, App
  Topology, BigQuery Connection, BigQuery Data Policy, Service Usage, Service
  Management, Telemetry) are unrelated to AdSense.
- Consider rotating/restricting the key since it was shared in plaintext.

## 4. Earnings panel - the 2 remaining clicks (unchanged)

1. Enable AdSense Management API on project `gen-lang-client-0751379865`:
   https://console.developers.google.com/apis/api/adsense.googleapis.com/overview?project=gen-lang-client-0751379865
2. adsense.google.com -> Access -> Users -> add
   `ais-gemini-key-9796c8af27d347e@18573703566.iam.gserviceaccount.com` (role Read).

Alternative path: complete the OAuth connect in the admin panel (project
`playbeat-507718`), then enable the same API on `playbeat-507718` instead.

Live check: worker status endpoint reports `serviceAccount.configured=true`,
`api.connected=true`; analytics returns Google's SERVICE_DISABLED error naming
project 18573703566 - confirming only the console click is missing.
