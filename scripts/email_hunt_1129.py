#!/usr/bin/env python3
"""Published-email hunter: fetch candidate sites directly, extract mailto:/text emails.
Only emails visibly published on the company's own pages count. Filters junk
(noreply, sentry, wix, cloudflare, schema, sent-to, file postfixes)."""
import re
import ssl
import urllib.request

SSL_CTX = ssl.create_default_context()
HDRS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
EMAIL_RE = re.compile(r"[a-zA-Z0-9_.+\-]+@[a-zA-Z0-9\-]+\.[a-zA-Z0-9.\-]{2,}")
BAD = ("noreply", "no-reply", "donotreply", "sentry", "wixpress", "example.",
       "schema", "yourdomain", "email@", "name@", "user@", "@2x", ".png", ".jpg",
       ".jpeg", ".gif", ".webp", ".svg", ".css", ".js", "test@", "sample@",
       "godaddy", "wix.com", "sentry.io", "@sentry", "cloudflare", "abc@",
       "jane@", "john@", "johndoe", "@domain", "domain.com", "email.com")

TARGETS = [
    ("PB-L-0016", "Elevate Accounting", "elevateauditing.com",
     ["https://elevateauditing.com/contact/", "https://elevateauditing.com/contact-us/",
      "https://elevateauditing.com/"]),
    ("PB-L-0010", "SKOLA", "skola.co.uk",
     ["https://www.skola.co.uk/contact-us.html", "https://www.skola.co.uk/contact.html",
      "https://www.skola.co.uk/"]),
    ("PB-L-0004", "Wimbledon School of English", "wimbledon-school.ac.uk",
     ["https://www.wimbledon-school.ac.uk/contact-us", "https://www.wimbledon-school.ac.uk/contact/",
      "https://www.wimbledon-school.ac.uk/"]),
    ("PB-L-0050", "Private GP Services", "privategpservices.co.uk",
     ["https://www.privategpservices.co.uk/contact-us/", "https://www.privategpservices.co.uk/contact/",
      "https://www.privategpservices.co.uk/"]),
    ("PB-L-0018", "London Doctors Clinic", "londondoctorsclinic.co.uk",
     ["https://www.londondoctorsclinic.co.uk/contact-us", "https://www.londondoctorsclinic.co.uk/contact/",
      "https://www.londondoctorsclinic.co.uk/"]),
]

def fetch(url):
    try:
        req = urllib.request.Request(url, headers=HDRS)
        with urllib.request.urlopen(req, timeout=20, context=SSL_CTX) as r:
            return r.read().decode("utf-8", errors="replace")
    except Exception as e:
        return f"__ERR__ {type(e).__name__}: {e}"

def clean(es):
    out = []
    for e in es:
        e = e.strip().strip(".").lower()
        if any(b in e for b in BAD):
            continue
        if e.endswith((".co.uk", ".com", ".ac.uk", ".ae", ".com.au", ".org", ".net", ".global")) is False:
            continue
        if len(e) > 45 or ".." in e:
            continue
        if e not in out:
            out.append(e)
    return out

for lid, name, domain, urls in TARGETS:
    print(f"===== {lid} {name} ({domain})")
    found = []
    for url in urls:
        html = fetch(url)
        if html.startswith("__ERR__"):
            print(f"  [{url}] {html.strip('__ERR__ ')}")
            continue
        mailtos = EMAIL_RE.findall(re.sub(r"%20|&#64;", "@", html))
        hits = clean(mailtos)
        on_domain = [e for e in hits if e.split("@")[1].split(".")[0] in domain.split(".")[0]
                     or domain.split(".")[0] in e.split("@")[1]]
        print(f"  [{url}] {len(html)//1000}KB -> {hits} (on-domain: {on_domain})")
        found.extend(on_domain or hits)
    uniq = []
    for e in found:
        if e not in uniq:
            uniq.append(e)
    print(f"  RESULT {lid}: {uniq[:4]}")
