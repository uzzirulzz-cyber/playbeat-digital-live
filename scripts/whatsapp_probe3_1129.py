#!/usr/bin/env python3
"""Test the second Meta token (meta_token.txt) for life + WhatsApp capability. No secrets printed."""
import json
import ssl
import urllib.request
import urllib.parse
import urllib.error

BASE = "/home/z/my-project/scripts"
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


for name in ("meta_token.txt", "meta_whatsapp_token.txt"):
    tok = open(f"{BASE}/{name}").read().strip()
    print(f"===== {name} =====")
    # self-debug
    d, err = call("https://graph.facebook.com/debug_token",
                  {"input_token": tok, "access_token": tok})
    if err:
        print(f"  self-debug error: {err.get('code')} {err.get('message')[:200]}")
    elif d.get("data", {}).get("is_valid"):
        dt = d["data"]
        print(f"  VALID token: type={dt.get('token_type')} app={dt.get('app_id')} "
              f"scopes={dt.get('scopes')} expires_at={dt.get('expires_at')}")
        print(f"  granular: {json.dumps(dt.get('granular_scopes', []))[:500]}")
    else:
        print(f"  token INVALID/EXPIRED (debug data: {json.dumps(d)[:200]})")
    # me
    d, err = call("https://graph.facebook.com/v21.0/me")
    if err:
        print(f"  /me error: {err.get('code')} {err.get('message')[:160]}")
    else:
        print(f"  /me OK: id={d.get('id')} name={d.get('name')}")
        # WABA edge
        d, err = call("https://graph.facebook.com/v21.0/me/whatsapp_business_accounts",
                      {"fields": "id,name"})
        if err:
            print(f"  WABA error: {err.get('code')} {err.get('message')[:160]}")
        else:
            print(f"  WABAs: {json.dumps(d)[:400]}")
