#!/usr/bin/env python3
"""Apply the owner-approved outbound sender channel to the storefront.

Owner approval (2026-11-28, IM): outbound sender channel = EMAIL DOMAIN.
Identity: sales@playbeat.digital  (dedicated B2B sales sender on the
SpaceMail-backed playbeat.digital domain; MX mx1/mx2.spacemail.com +
SPF include:spf.spacemail.com verified live on 2026-11-28).

What this does (idempotent):
  1. pbwork/home-page.html  — footer contact identity (sales + support)
  2. pbwork/privacy.html    — contact block gains the business/outreach line
  3. pbwork/worker.final.js — embedded HOME_PAGE_HTML / PRIVACY_HTML strings
     refreshed from (1)/(2) via proper JS-string rescanning (json.dumps escaping)

Run AFTER scripts/build_home_redesign.py if that is ever re-run (this script
re-applies on top; safe to run any number of times).
"""
import json, re, sys

ROOT = "/home/z/my-project"
HOME = f"{ROOT}/pbwork/home-page.html"
PRIVACY = f"{ROOT}/pbwork/privacy.html"
WORKER = f"{ROOT}/pbwork/worker.final.js"

SALES = "sales@playbeat.digital"
SUPPORT = "support@playbeat.digital"
MARKER = "data-pb-contact-identity"

# ---------- 1) storefront footer ----------
home = open(HOME, encoding="utf-8").read()
if MARKER not in home:
    tagline = '<p style="margin-top:10px;color:var(--mut);font-size:12px">The Gateway to Digital Subscriptions</p>'
    assert tagline in home, "footer tagline anchor not found"
    contact_html = (
        tagline
        + f'\n    <div {MARKER} style="margin-top:14px;font-size:12px;line-height:1.9">'
        + f'\n      <p style="color:var(--mut)">Sales &amp; partnerships: <a href="mailto:{SALES}" style="color:var(--gold);text-decoration:none">{SALES}</a></p>'
        + f'\n      <p style="color:var(--mut)">Support: <a href="mailto:{SUPPORT}" style="color:var(--gold);text-decoration:none">{SUPPORT}</a></p>'
        + "\n    </div>"
    )
    home = home.replace(tagline, contact_html, 1)
    print("home-page.html: contact identity added")
else:
    print("home-page.html: contact identity already present")

# footer Quick Links: Home still pointed at '#'
if '<li><a href="#">Home</a></li>' in home:
    home = home.replace('<li><a href="#">Home</a></li>', '<li><a href="/">Home</a></li>', 1)
    print("home-page.html: footer Home link fixed to /")

open(HOME, "w", encoding="utf-8").write(home)

# ---------- 2) privacy contact block ----------
priv = open(PRIVACY, encoding="utf-8").read()
sales_line = "Business inquiries and B2B outreach"
if sales_line not in priv:
    anchor = (
        "General questions and privacy requests: "
        f'<a href="mailto:{SUPPORT}">{SUPPORT}</a><br>'
    )
    assert anchor in priv, "privacy contact anchor not found"
    add = (
        f'    Business inquiries and B2B outreach: <a href="mailto:{SALES}">{SALES}</a><br>\n'
    )
    priv = priv.replace(anchor, "    " + anchor + "\n" + add, 1)
    print("privacy.html: business outreach line added")
else:
    print("privacy.html: business outreach line already present")
open(PRIVACY, "w", encoding="utf-8").write(priv)

# ---------- 3) worker embedded strings ----------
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
            # closing quote; expect optional ; right after
            j = i + 1
            if j < len(src) and src[j] == ";":
                j += 1
            return m.start(), j
        i += 1
    raise AssertionError(f"{var_name} closing quote not found")

w = open(WORKER, encoding="utf-8").read()
for var_name, path in (("HOME_PAGE_HTML", HOME), ("PRIVACY_HTML", PRIVACY)):
    new_js = json.dumps(open(path, encoding="utf-8").read())
    start, end = rescan_js_string(w, var_name)
    w = w[:start] + f"var {var_name} = " + new_js + w[end:]
    print(f"worker.final.js: {var_name} refreshed ({len(new_js):,} chars escaped)")

open(WORKER, "w", encoding="utf-8").write(w)

# ---------- sanity ----------
final = open(WORKER, encoding="utf-8").read()
for token in [SALES, MARKER, "var HOME_PAGE_HTML", "var PRIVACY_HTML", "function homePageResponse"]:
    assert token in final, f"missing in worker: {token}"
print("SANITY OK — sales identity present in embedded storefront + privacy HTML")
