#!/usr/bin/env python3
"""Capture the exact Graph API error bodies for the WhatsApp probe (no secrets printed)."""
import json
import ssl
import urllib.request
import urllib.parse
import urllib.error

BASE = "/home/z/my-project/scripts"
tok = open(f"{BASE}/meta_whatsapp_token.txt").read().strip()
app = {}
for line in open(f"{BASE}/meta_app_credentials.txt"):
    line = line.strip()
    if "=" in line:
        k, v = line.split("=", 1)
        app[k.strip()] = v.strip()
APP_TOKEN = f"{app['app_id']}|{app['app_secret']}"
CTX = ssl.create_default_context()


def call(url, params=None):
    if params:
        url = url + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "playbeat-probe/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
            return json.load(r), None
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        try:
            return None, json.loads(body).get("error", {})
        except Exception:
            return None, {"message": body[:300], "type": "raw"}


for label, url, params in (
    ("debug_token", "https://graph.facebook.com/debug_token",
     {"input_token": tok, "access_token": APP_TOKEN}),
    ("me", "https://graph.facebook.com/v21.0/me", None),
    ("me_v18", "https://graph.facebook.com/v18.0/me", None),
    ("waba", "https://graph.facebook.com/v21.0/me/whatsapp_business_accounts",
     {"fields": "id,name"}),
):
    d, err = call(url, params)
    if err:
        print(f"[{label}] error: code={err.get('code')} subcode={err.get('error_subcode')} "
              f"type={err.get('type')}\n  message: {err.get('message')}")
    else:
        print(f"[{label}] OK: {json.dumps(d)[:400]}")
