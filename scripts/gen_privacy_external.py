#!/usr/bin/env python3
"""Generate corrected privacy policy pages for playbeatarena.asia and
playbeatdigital.world.

Both sites serve Google AdSense ads (ads.txt + adsbygoogle.js confirmed) while
their current /privacy-policy pages claim "no advertising cookies, pixels or
third-party ad networks" - a direct violation of AdSense program policies.
These replacements keep every still-true statement from the old pages, remove
the false claims, and add the Google-mandated advertising disclosure.
"""
from pathlib import Path

TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Privacy Policy &middot; {BRAND}</title>
<meta name="description" content="How {BRAND} ({DOMAIN}) handles data, cookies and advertising for its free live TV streaming directory.">
<meta name="robots" content="index,follow">
<style>
:root{{color-scheme:dark}}
*{{box-sizing:border-box}}
body{{margin:0;background:#0a0714;color:#ece8f7;font:16px/1.75 Inter,system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
.wrap{{max-width:880px;margin:0 auto;padding:0 20px}}
.site-head{{border-bottom:1px solid #2b2440;background:#0d0a18}}
.site-head .wrap{{display:flex;align-items:center;justify-content:space-between;height:64px}}
.brand{{color:#fff;font-weight:700;font-size:18px;text-decoration:none;letter-spacing:.2px}}
.brand span{{color:#a08fff}}
nav a{{color:#c3bcdc;text-decoration:none;margin-left:18px;font-size:14px}}
nav a:hover,nav a.active{{color:#fff}}
main{{padding:38px 0 64px}}
h1{{font-size:32px;line-height:1.25;margin:8px 0 12px;color:#fff}}
h2{{font-size:20px;line-height:1.4;color:#fff;margin:38px 0 12px;border-top:1px solid #2b2440;padding-top:26px}}
h3{{font-size:16px;color:#e3ddfa;margin:24px 0 8px}}
p,li{{color:#cfc8e6}}
ul,ol{{padding-left:22px;margin:10px 0}}
li{{margin:6px 0}}
.meta-line{{color:#9d92bd;font-size:13px;margin:0 0 6px}}
.box{{background:#151027;border:1px solid #3a2f63;border-radius:10px;padding:16px 20px;margin:18px 0}}
.box h3{{margin-top:2px}}
a{{color:#a99dff}}
code{{background:#1c1533;border:1px solid #3a2f63;border-radius:4px;padding:1px 6px;font-size:14px;color:#e3ddfa}}
footer{{border-top:1px solid #2b2440;padding:22px 0 44px;color:#8d81ad;font-size:13px}}
[dir="rtl"]{{text-align:right}}
@media print{{body{{background:#fff;color:#111}}p,li,td{{color:#222}}.site-head,footer{{background:#fff;border-color:#ccc}}h1,h2,h3,.brand{{color:#000}}nav{{display:none}}}}
</style>
</head>
<body>
<header class="site-head">
  <div class="wrap">
    <a class="brand" href="/">{BRAND_HTML}</a>
    <nav>
      <a href="/">Home</a>
      <a href="/terms">Terms</a>
      <a class="active" href="/privacy-policy">Privacy</a>
      <a href="mailto:{CONTACT}">Contact</a>
    </nav>
  </div>
</header>
<main class="wrap">
  <p class="meta-line">Last updated: November 24, 2026</p>
  <p class="meta-line">Applies to the website {DOMAIN}</p>
  <h1>Privacy Policy</h1>

  <div class="box">
    <h3>The short version</h3>
    <ul>
      <li><strong>No accounts.</strong> {BRAND} has no sign-up and no sign-in. We never ask for your name, email address, phone number or payment details.</li>
      <li><strong>Your preferences stay on your device.</strong> Favorite channels and watch history are stored only in your own browser's local storage and never reach our servers.</li>
      <li><strong>Advertising.</strong> The free service is funded by ads served by Google (AdSense). Google and its partners may use cookies to show ads based on your visits to this and other sites, and you can opt out at any time.</li>
      <li><strong>Streams come from third parties.</strong> When you press play, your browser connects directly to the broadcaster's servers. We never proxy or store the video.</li>
    </ul>
  </div>
{EXTRA_SUMMARY}
  <h2>1. Who we are</h2>
  <p>{BRAND} (&quot;we&quot;, &quot;us&quot;) operates the website {DOMAIN}, {TAGLINE}. This Privacy Policy explains what data the service handles, why, and the choices you have. This page complements our <a href="/terms">Terms of Service</a>, <a href="/about">About</a> and content policy pages. Questions: <a href="mailto:{CONTACT}">{CONTACT}</a>.</p>

  <h2>2. What we do not collect</h2>
  <ul>
    <li>No names, email addresses, phone numbers or payment details.</li>
    <li>No account credentials &mdash; there is nothing to register for.</li>
    <li>No first-party analytics, telemetry, session recording or fingerprinting of our own.</li>
    <li>No watch history on our servers &mdash; we could not see it if we tried.</li>
    <li>We do not sell personal information, because we do not collect it.</li>
  </ul>

  <h2>3. What stays in your browser</h2>
  <p>When you favorite a channel or watch something, {BRAND} stores those preferences locally in your browser using the <code>localStorage</code> API under keys prefixed with <code>playbeat:</code>. This data is accessible only to your own browser on your own device; it is never transmitted to us. Clearing your browser's site data removes it permanently. Because there is no account, we cannot recover it for you either.</p>

  <h2>4. Advertising and cookies</h2>
  <p>{BRAND} is a free service funded by advertising. We display ads through <strong>Google AdSense</strong> (publisher ID pub-9777611286139666).</p>
  <ul>
    <li>Third-party vendors, including Google, use cookies to serve ads based on a user's prior visits to this website or other websites.</li>
    <li>Google's use of advertising cookies (including the DoubleClick DART cookie) enables it and its partners to serve ads to you based on your visit to our site and/or other sites on the Internet.</li>
    <li>You may opt out of personalized advertising by visiting <a href="https://adssettings.google.com" rel="noopener">Google Ads Settings</a>, or opt out of third-party vendor cookies for personalized advertising at <a href="https://www.aboutads.info/choices/" rel="noopener">www.aboutads.info/choices</a>.</li>
    <li>For details of how Google uses data from sites like ours, see <a href="https://policies.google.com/technologies/ads" rel="noopener">policies.google.com/technologies/ads</a>.</li>
  </ul>
  <p>Advertising cookies are set by Google and its certified partners, not by us. We do not set advertising cookies ourselves and we have no access to their contents. Where required by law (for example in the EEA/UK), Google applies additional consent controls for personalized advertising.</p>

  <h2>5. Third-party streams</h2>
  <p>{BRAND} is a directory and player for publicly available free-to-air television. When you press play, your browser connects <em>directly</em> to the broadcaster's or the public index's streaming servers &mdash; we never proxy, transcode or relay the video. Those third parties may log your IP address and request details under their own privacy policies, exactly as they would if you visited their channels through any other player. We have no access to, and no control over, their logging.</p>
  <p>Channel names and logos shown in the catalog are served from the open-source <a href="https://github.com/iptv-org/iptv" rel="noopener">iptv-org</a> index and the broadcasters' public servers for identification purposes only.</p>

  <h2>6. Hosting and server logs</h2>
  <p>This website is hosted on Vercel Inc. Like any web host, Vercel processes standard request data (such as IP address, user agent and requested URL) to deliver pages, protect against abuse and comply with law. That data is governed by <a href="https://vercel.com/legal/privacy-policy" rel="noopener">Vercel's privacy policy</a>, and {BRAND} does not use it to profile you.</p>

  <h2>7. How information is used and shared</h2>
  <ul>
    <li><strong>Google</strong> (AdSense) receives cookie and device data as described in section 4 to serve and measure ads.</li>
    <li><strong>Vercel Inc.</strong> processes hosting and security data as described in section 6.</li>
    <li><strong>Stream providers</strong> see your connection as described in section 5.</li>
    <li><strong>Legal.</strong> Where required by law, we may disclose data held by our providers to competent authorities.</li>
  </ul>

  <h2>8. Your rights and choices</h2>
  <p>There is no account and no personal profile to access or delete: your viewing preferences never leave your device, and clearing site data erases them. Depending on where you live (including the EEA/UK under the GDPR and California under the CCPA), you may have rights to access, correct or delete personal data held about you. Any such data exists only with the providers named above (Google, Vercel, stream hosts); contact us and we will help you route requests to the right provider. You can control advertising cookies through the opt-out links in section 4 or your browser settings.</p>

  <h2>9. Children</h2>
  <p>{BRAND} is a general-audience service and does not knowingly collect any personal information from anyone, including children under 13. We collect no personal information at all, so none is stored from any age group.</p>

  <h2>10. Changes to this policy</h2>
  <p>If this policy changes, the revised version will be posted on this page with a new &quot;Last updated&quot; date. Material changes will be highlighted on the site for a reasonable period.</p>

  <h2>11. Contact us</h2>
  <div class="box">
    <p><strong>{BRAND}</strong><br>
    Email: <a href="mailto:{CONTACT}">{CONTACT}</a><br>
    Alternate contact: <a href="mailto:playbeattv_admin@proton.me">playbeattv_admin@proton.me</a><br>
    Website: {DOMAIN}</p>
    <p>We aim to respond to privacy questions within 30 days, and usually within a few business days.</p>
  </div>
</main>
<footer>
  <div class="wrap">
    {BRAND} &middot; <a href="{HOME}">{DOMAIN}</a> &middot; <a href="/terms">Terms of Service</a> &middot; <a href="/privacy-policy">Privacy Policy</a>
  </div>
</footer>
</body>
</html>
"""

SITES = [
    {
        'BRAND': 'Playbeat Arena Asia',
        'BRAND_HTML': 'Playbeat<span>Arena Asia</span>',
        'DOMAIN': 'https://playbeatarena.asia',
        'HOME': 'https://playbeatarena.asia',
        'CONTACT': 'playbeatdigital@gmail.com',
        'TAGLINE': 'a searchable directory and player front-end for publicly available free-to-air cricket, desi and Asian television channels',
        'EXTRA_SUMMARY': '',
    },
    {
        'BRAND': 'Playbeat Arena Europe',
        'BRAND_HTML': 'Playbeat<span>Arena Europe</span>',
        'DOMAIN': 'https://playbeatarena.online',
        'HOME': 'https://playbeatarena.online',
        'CONTACT': 'playbeatdigital@gmail.com',
        'TAGLINE': 'a searchable directory and player front-end for publicly available free-to-air European and football television channels',
        'EXTRA_SUMMARY': '',
    },
    {
        'BRAND': 'Playbeat Digital World',
        'BRAND_HTML': 'Playbeat<span>Digital World</span>',
        'DOMAIN': 'https://playbeatdigital.world',
        'HOME': 'https://playbeatdigital.world',
        'CONTACT': 'playbeatdigital@gmail.com',
        'TAGLINE': 'a searchable directory and player front-end for publicly available free-to-air Arabic, Islamic and Middle Eastern television channels',
        'EXTRA_SUMMARY': (
            '\n  <div class="box" dir="rtl" lang="ar">\n'
            '    <h3>\u0627\u0644\u062e\u0644\u0627\u0635\u0629 \u0628\u0627\u0644\u0639\u0631\u0628\u064a\u0629</h3>\n'
            '    <p>\u0644\u0627 \u064a\u0648\u062c\u062f \u062d\u0633\u0627\u0628\u0627\u062a \u0623\u0648 \u062a\u0633\u062c\u064a\u0644 \u0641\u064a \u062e\u062f\u0645\u0629 Playbeat Digital World\u060c \u0648\u0644\u0627 \u0646\u062c\u0645\u0639 \u0623\u064a \u0645\u0639\u0644\u0648\u0645\u0627\u062a \u0634\u062e\u0635\u064a\u0629. '
            '\u062a\u0636\u0644 \u0642\u0648\u0627\u0626\u0645 \u0627\u0644\u0642\u0646\u0648\u0627\u062a \u0627\u0644\u0645\u0641\u0636\u0644\u0629 \u0648\u0633\u062c\u0644 \u0627\u0644\u0645\u0634\u0627\u0647\u062f\u0627\u062a \u0641\u064a \u0645\u062a\u0635\u0641\u062d\u0643 \u0641\u0642\u0637. '
            '\u0627\u0644\u062e\u062f\u0645\u0629 \u0645\u062c\u0627\u0646\u064a\u0629 \u0648\u062a\u062a\u0645\u0648\u0644 \u0628\u0648\u0627\u0633\u0637\u0629 \u0625\u0639\u0644\u0627\u0646\u0627\u062a Google AdSense\u060c \u0648\u0642\u062f \u064a\u0633\u062a\u062e\u062f\u0645 Google \u0645\u0644\u0641\u0627\u062a \u062a\u0639\u0631\u064a\u0641 \u0644\u0639\u0631\u0636 \u0625\u0639\u0644\u0627\u0646\u0627\u062a \u0645\u0628\u0646\u064a\u0629 \u0639\u0644\u0649 \u0632\u064a\u0627\u0631\u0627\u062a\u0643. '
            '\u064a\u0645\u0643\u0646\u0643 \u0625\u064a\u0642\u0627\u0641 \u0627\u0644\u0625\u0639\u0644\u0627\u0646\u0627\u062a \u0627\u0644\u0645\u062e\u0635\u0635\u0629 \u0639\u0628\u0631 adssettings.google.com\u060c \u0648\u0644\u0644\u0627\u0633\u0626\u0644\u0629 \u0627\u062a\u0635\u0644 \u0628\u0646\u0627 \u0639\u0644\u0649 playbeatdigital@gmail.com.</p>\n'
            '  </div>'
        ),
    },
]

OUT = Path('/home/z/my-project/download')
OUT.mkdir(exist_ok=True)
for s in SITES:
    fname = 'privacy-' + s['HOME'].split('//')[1].replace('.', '-') + '.html'
    html_text = TEMPLATE.format(**s)
    (OUT / fname).write_text(html_text, encoding='utf-8')
    print(f'wrote {fname}: {len(html_text)} bytes')
