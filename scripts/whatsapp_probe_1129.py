#!/usr/bin/env python3
"""Meta WhatsApp capability probe (read-only) — never prints the token.
1. introspect meta_whatsapp_token.txt via debug_token (app_id|app_secret app token)
2. list WABAs + phone numbers + message templates visible to the token
Prints only identifiers/names/statuses, no secrets."""
import json
import ssl
import urllib.request
import urllib.parse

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
V = "v21.0"


def call(url, params=None):
    if params:
        url = url + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "playbeat-probe/1.0"})
    with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
        return json.load(r)


print("== 1. debug_token ==")
try:
    d = call(f"https://graph.facebook.com/debug_token",
             {"input_token": tok, "access_token": APP_TOKEN})
    dt = d.get("data", {})
    print(f"  is_valid: {dt.get('is_valid')}")
    print(f"  type: {dt.get('token_type')}  app: {dt.get('app_id')}")
    print(f"  scopes: {dt.get('scopes')}")
    exp = dt.get("expires_at")
    print(f"  expires_at: {exp}" + ("  (never)" if exp == 0 else ""))
    print(f"  granular_scopes: {json.dumps(dt.get('granular_scopes', []))[:600]}")
except Exception as e:
    print(f"  debug_token failed: {type(e).__name__}: {e}")

print("\n== 2. /me identity ==")
try:
    me = call(f"https://graph.facebook.com/{V}/me")
    print(f"  id: {me.get('id')}  name: {me.get('name')}  category: {me.get('category', '')}")
except Exception as e:
    print(f"  /me failed: {type(e).__name__}: {e}")

print("\n== 3. WABA discovery ==")
phone_ids = []
try:
    wabas = call(f"https://graph.facebook.com/{V}/me/whatsapp_business_accounts",
                 {"fields": "id,name,account_review_status,health_status"})
    for w in wabas.get("data", []):
        print(f"  WABA: {w.get('id')}  {w.get('name')}  review={w.get('account_review_status')}")
        try:
            ph = call(f"https://graph.facebook.com/{V}/{w['id']}/phone_numbers",
                      {"fields": "id,display_phone_number,verified_name,quality_rating,code_verification_status"})
            for p in ph.get("data", []):
                print(f"    phone: {p.get('id')}  {p.get('display_phone_number')}  "
                      f"verified={p.get('verified_name')}  quality={p.get('quality_rating')}  "
                      f"code={p.get('code_verification_status')}")
                phone_ids.append(p["id"])
        except Exception as e:
            print(f"    phone_numbers failed: {type(e).__name__}: {e}")
except Exception as e:
    print(f"  WABA edge failed: {type(e).__name__}: {e}")

print("\n== 4. templates (per phone id's WABA / direct) ==")
try:
    tpl = call(f"https://graph.facebook.com/{V}/me/message_templates",
               {"fields": "name,status,language,category", "limit": 50})
    for t in tpl.get("data", []):
        print(f"  template: {t.get('name')}  status={t.get('status')}  "
              f"lang={t.get('language')}  cat={t.get('category')}")
    if not tpl.get("data"):
        print("  (none visible)")
except Exception as e:
    print(f"  message_templates failed: {type(e).__name__}: {e}")

print("\nRESULT: phone_number_ids=" + (",".join(phone_ids) if phone_ids else "NONE"))
