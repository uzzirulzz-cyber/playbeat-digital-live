#!/usr/bin/env python3
"""Apply the owner-provided WhatsApp Business number to the storefront.

Owner input (2026-11-28, IM): WhatsApp Business number = +92 334 107333
(wa.me click-to-chat: https://wa.me/92334107333 — applied verbatim, exactly
as given; see the format note in download/OUTREACH_CHANNEL_APPROVED.md).

This makes WhatsApp Business the approved CONTACT channel shown on the
storefront (inbound click-to-chat alongside sales@/support@ email). It does
NOT enable agent-driven WhatsApp sending — that still requires a Meta
WhatsApp Business API setup (Phone Number ID + token) via the admin panel.

What this does (idempotent):
  1. pbwork/home-page.html  — footer contact identity gains WhatsApp line
  2. pbwork/privacy.html    — §13 contact box gains WhatsApp line
  3. pbwork/terms.html      — §11 contact box gains WhatsApp line
  4. pbwork/worker.final.js — embedded HOME_PAGE_HTML / PRIVACY_HTML /
     TERMS_HTML strings refreshed from (1)/(2)/(3) via JS-string rescanning

Run AFTER scripts/apply_sender_channel_20261128.py; safe to run repeatedly.
"""
import json, re, subprocess

ROOT = "/home/z/my-project"
HOME = f"{ROOT}/pbwork/home-page.html"
PRIVACY = f"{ROOT}/pbwork/privacy.html"
TERMS = f"{ROOT}/pbwork/terms.html"
WORKER = f"{ROOT}/pbwork/worker.final.js"

WA_RAW = "92334107333"
WA_LINK = f"https://wa.me/{WA_RAW}"
WA_DISPLAY = "+92 334 107333"
MARKER = WA_LINK  # idempotency marker: the wa.me URL itself


def style_link():
    return (
        f'<a href="{WA_LINK}" target="_blank" rel="noopener" '
        f'style="color:var(--gold);text-decoration:none">{WA_DISPLAY}</a>'
    )


def plain_link():
    return f'<a href="{WA_LINK}" target="_blank" rel="noopener">{WA_DISPLAY}</a>'


# ---------- 1) storefront footer ----------
home = open(HOME, encoding="utf-8").read()
if MARKER not in home:
    anchor = (
        '<p style="color:var(--mut)">Support: '
        '<a href="mailto:support@playbeat.digital" '
        'style="color:var(--gold);text-decoration:none">support@playbeat.digital</a></p>'
    )
    assert anchor in home, "home footer support anchor not found"
    wa_line = (
        '<p style="color:var(--mut)">WhatsApp Business: ' + style_link() + "</p>"
    )
    home = home.replace(anchor, anchor + "\n      " + wa_line, 1)
    print("home-page.html: WhatsApp Business line added to footer contact identity")
else:
    print("home-page.html: WhatsApp line already present")
open(HOME, "w", encoding="utf-8").write(home)

# ---------- 2) privacy contact box ----------
priv = open(PRIVACY, encoding="utf-8").read()
if MARKER not in priv:
    anchor = (
        '    Business inquiries and B2B outreach: '
        '<a href="mailto:sales@playbeat.digital">sales@playbeat.digital</a><br>'
    )
    assert anchor in priv, "privacy contact anchor not found"
    wa_line = f"    WhatsApp Business: {plain_link()}<br>"
    priv = priv.replace(anchor, anchor + "\n" + wa_line, 1)
    print("privacy.html: WhatsApp Business line added to §13 contact box")
else:
    print("privacy.html: WhatsApp line already present")
open(PRIVACY, "w", encoding="utf-8").write(priv)

# ---------- 3) terms contact box ----------
terms = open(TERMS, encoding="utf-8").read()
if MARKER not in terms:
    anchor = (
        "    Support and orders: "
        '<a href="mailto:support@playbeat.digital">support@playbeat.digital</a><br>'
    )
    assert anchor in terms, "terms contact anchor not found"
    wa_line = f"    WhatsApp Business: {plain_link()}<br>"
    terms = terms.replace(anchor, anchor + "\n" + wa_line, 1)
    print("terms.html: WhatsApp Business line added to §11 contact box")
else:
    print("terms.html: WhatsApp line already present")
open(TERMS, "w", encoding="utf-8").write(terms)

# ---------- 4) worker embedded strings ----------
def rescan_js_string(src: str, var_name: str):
    """Return (start_idx_of_var, end_idx_after_semicolon) of  var NAME = "...";
    scanning with real JS string-escape awareness."""
    m = re.search(r'var ' + re.escape(var_name) + r' = "', src)
    assert m, f"{var_name} not found in worker"
    i = m.end()  # first char inside the string
    while i < len(src):
        ch = src[i]
        if ch == "\\":
            i += 2
            continue
        if ch == '"':
            j = i + 1
            if j < len(src) and src[j] == ";":
                j += 1
            return m.start(), j
        i += 1
    raise AssertionError(f"{var_name} closing quote not found")


w = open(WORKER, encoding="utf-8").read()
for var_name, path in (
    ("HOME_PAGE_HTML", HOME),
    ("PRIVACY_HTML", PRIVACY),
    ("TERMS_HTML", TERMS),
):
    new_js = json.dumps(open(path, encoding="utf-8").read())
    start, end = rescan_js_string(w, var_name)
    w = w[:start] + f"var {var_name} = " + new_js + w[end:]
    print(f"worker.final.js: {var_name} refreshed ({len(new_js):,} chars escaped)")

open(WORKER, "w", encoding="utf-8").write(w)

# ---------- sanity ----------
final = open(WORKER, encoding="utf-8").read()
for token in [WA_LINK, WA_DISPLAY, "sales@playbeat.digital",
              "var HOME_PAGE_HTML", "var PRIVACY_HTML", "var TERMS_HTML",
              "function homePageResponse"]:
    assert token in final, f"missing in worker: {token}"

for path in (HOME, PRIVACY, TERMS):
    body = open(path, encoding="utf-8").read()
    assert WA_LINK in body, f"missing {WA_LINK} in {path}"

r = subprocess.run(["node", "--check", WORKER], capture_output=True, text=True)
assert r.returncode == 0, f"node --check failed: {r.stderr[:500]}"
print("node --check: OK")
print("SANITY OK — WhatsApp Business click-to-chat present in all 3 pages + worker bundle")
