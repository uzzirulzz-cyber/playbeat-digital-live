#!/usr/bin/env python3
"""Mint a fresh admin session for the playbeat.digital worker and probe the LIVE
WhatsApp config via /api/admin/meta/whatsapp. Prints identifiers/statuses only —
never the session token, never the admin password, never the WhatsApp token."""
import json
import ssl
import urllib.request
import urllib.error

BASE = "/home/z/my-project"
ORIGIN = "https://playbeat.digital"
CTX = ssl.create_default_context()
ADMIN_PW_FILE = f"{BASE}/scripts/admin_pw_1129.txt"  # holds the worker admin password, chmod 600


def post(path, payload, bearer=None):
    headers = {"Content-Type": "application/json", "User-Agent": "playbeat-ops/1.0"}
    if bearer:
        headers["Authorization"] = "Bearer " + bearer
    req = urllib.request.Request(ORIGIN + path, data=json.dumps(payload).encode(),
                                 headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
        return json.load(r)


def get(path, bearer):
    req = urllib.request.Request(ORIGIN + path, headers={
        "Authorization": "Bearer " + bearer, "User-Agent": "playbeat-ops/1.0"})
    with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
        return json.load(r)


# 1) fresh admin session
pw = open(ADMIN_PW_FILE).read().strip()
try:
    r = post("/api/admin/login", {"password": pw})
except urllib.error.HTTPError as e:
    print(f"login HTTP {e.code}: {e.read().decode(errors='replace')[:200]}")
    raise SystemExit(1)
assert r.get("ok"), f"login failed: {r}"
tok = r["token"]
with open(f"{BASE}/scripts/admin_token.tmp", "w") as f:
    f.write(tok)
import os
os.chmod(f"{BASE}/scripts/admin_token.tmp", 0o600)
print(f"login OK, session expiresAt={r.get('expiresAt')} (token saved 600, not printed)")

# 2) live WhatsApp status
try:
    w = get("/api/admin/meta/whatsapp", tok)
except urllib.error.HTTPError as e:
    print(f"whatsapp status HTTP {e.code}: {e.read().decode(errors='replace')[:300]}")
    raise SystemExit(1)
print(f"\nconnected: {w.get('connected')}   source: {w.get('source')}   "
      f"tokenSource: {w.get('tokenSource')}")
print(f"waPhoneNumberId (configured): {w.get('waPhoneNumberId')}")
if w.get("error"):
    print(f"probe error: {w.get('error')}")
if w.get("permissions") is not None:
    print(f"whatsapp permissions: {w.get('permissions')}")
waba = w.get("waba") or {}
if waba:
    print(f"WABA: {waba.get('id')}  {waba.get('name')}  review={waba.get('account_review_status')}")
    for p in waba.get("phoneNumbers", []):
        print(f"  phone: {p.get('id')}  {p.get('display_phone_number')}  "
              f"verified={p.get('verified_name')}  quality={p.get('quality_rating')}")
    for t in waba.get("templates", [])[:20]:
        print(f"  template: {t.get('name')}  status={t.get('status')}  lang={t.get('language')}")
if w.get("note"):
    print(f"note: {w.get('note')}")
