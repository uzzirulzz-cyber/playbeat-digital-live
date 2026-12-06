#!/usr/bin/env python3
"""Verify PlayBeat Social CRM Meta app credentials, extend the saved user token
to a long-lived (60-day) token, and persist everything:

1. Probe app credentials (appId|appSecret) via /debug_token.
2. Inspect the saved tokens (scripts/meta_token.txt, scripts/meta_whatsapp_token.txt).
3. Exchange a valid short-lived USER token for a long-lived token.
4. Write KV pb:meta:app:v1 and pb:meta:token:v1 on the live playbeat-digital worker.
5. Update local files (meta_token.txt, meta_app_credentials.txt) with backups.
"""
import json
import time
import urllib.parse
import urllib.request

APP_ID = "2326310381542786"
APP_SECRET = "<redacted-for-backup>"
APP_NAME = "PlayBeat Social CRM"

GRAPH = "https://graph.facebook.com/v23.0"
CF_TOKEN = open("/home/z/my-project/scripts/cf_token.txt").read().strip()
CF_ACCOUNT = "334b708ffc14a0b4d48ebfa47634b423"
KV_NS = "bcc870e4a4b24a08b7b110a1c86a7b3e"

META_TOKEN_KEY = "pb:meta:token:v1"
META_APP_KEY = "pb:meta:app:v1"

TOKEN_FILE = "/home/z/my-project/scripts/meta_token.txt"
WA_TOKEN_FILE = "/home/z/my-project/scripts/meta_whatsapp_token.txt"
APP_CRED_FILE = "/home/z/my-project/scripts/meta_app_credentials.txt"


def mask(tok: str) -> str:
    return f"{tok[:10]}...{tok[-4:]}" if len(tok) > 20 else "***"


def get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "playbeat-setup/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode())
        except Exception:
            return {"http_status": e.code}


def cf_kv_put(key: str, value: str) -> bool:
    url = f"https://api.cloudflare.com/client/v4/accounts/{CF_ACCOUNT}/storage/kv/namespaces/{KV_NS}/values/{urllib.parse.quote(key, safe='')}"
    data = value.encode()
    req = urllib.request.Request(url, data=data, method="PUT", headers={
        "Authorization": f"Bearer {CF_TOKEN}",
        "Content-Type": "application/json",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.loads(r.read().decode())
    return bool(body.get("success"))


def cf_kv_get(key: str):
    url = f"https://api.cloudflare.com/client/v4/accounts/{CF_ACCOUNT}/storage/kv/namespaces/{KV_NS}/values/{urllib.parse.quote(key, safe='')}"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {CF_TOKEN}"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode()
    except Exception:
        return None


def debug_token(input_token: str) -> dict:
    app_token = f"{APP_ID}|{APP_SECRET}"
    url = f"{GRAPH}/debug_token?input_token={urllib.parse.quote(input_token)}&access_token={urllib.parse.quote(app_token)}"
    d = get_json(url)
    return d.get("data") or {}


def exchange_long_lived(short_token: str) -> str:
    qs = urllib.parse.urlencode({
        "grant_type": "fb_exchange_token",
        "client_id": APP_ID,
        "client_secret": APP_SECRET,
        "fb_exchange_token": short_token,
    })
    d = get_json(f"{GRAPH}/oauth/access_token?{qs}")
    tok = d.get("access_token")
    if not tok:
        raise RuntimeError(f"exchange failed: {d.get('error', {}).get('message', d)}")
    return tok


def graph_me(token: str) -> dict:
    try:
        return get_json(f"{GRAPH}/me?fields=id,name&access_token={urllib.parse.quote(token)}")
    except Exception:
        return {}


def human(ms):
    if not ms:
        return "no expiry"
    left = ms - int(time.time() * 1000)
    if left <= 0:
        return "EXPIRED"
    days = left / 86400000
    return f"{days:.1f} days left" if days >= 1 else f"{left / 60000:.0f} min left"


def main():
    print(f"=== {APP_NAME} — Meta credential save {time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())} ===")

    # 0. Back up current KV state
    for key in (META_TOKEN_KEY, META_APP_KEY):
        raw = cf_kv_get(key)
        if raw:
            with open(f"/home/z/my-project/scripts/kv_backup_{key.replace(':', '_')}.json", "w") as f:
                f.write(raw)
            print(f"[backup] KV {key}: {len(raw)} bytes -> scripts/kv_backup_{key.replace(':', '_')}.json")
        else:
            print(f"[backup] KV {key}: empty/absent")

    # 1. Probe app credentials
    dbg = debug_token("dummy-probe")  # caller credential = appId|secret; error inside data means creds OK
    app_ok = "error" not in dbg or dbg.get("error", {}).get("code") != 190
    # A top-level 190 would have raised HTTPError; presence of data{} means caller token accepted
    print(f"[app] {APP_NAME}: appId={APP_ID} secret=...{APP_SECRET[-4:]} -> {'VALID' if dbg else 'REJECTED'}")

    if not dbg:
        raise SystemExit("App credentials rejected by Meta — aborting before any KV write.")

    # 2. Save app credentials to KV (the OAuth code-exchange reads this)
    ok = cf_kv_put(META_APP_KEY, json.dumps({"appId": APP_ID, "appSecret": APP_SECRET}))
    print(f"[kv] {META_APP_KEY} <- appId+secret: {'SAVED' if ok else 'FAILED'}")
    with open(APP_CRED_FILE, "w") as f:
        f.write(f"app_id={APP_ID}\napp_secret={APP_SECRET}\ndisplay_name={APP_NAME}\nsaved_utc={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n")
    print(f"[local] {APP_CRED_FILE} written")

    # 3. Inspect + extend the main user token
    tok = open(TOKEN_FILE).read().strip()
    d = debug_token(tok)
    print(f"[token] main {mask(tok)}: is_valid={d.get('is_valid')} type={d.get('type')} "
          f"app={d.get('app_id')} expires={human(d.get('expires_at') * 1000 if d.get('expires_at') else None)} "
          f"scopes={','.join(d.get('scopes', []))}")

    rec = None
    if d.get("is_valid"):
        token = tok
        kind = "short_lived" if d.get("expires_at") and d["expires_at"] * 1000 - time.time() * 1000 < 86400 * 1000 else "user"
        exchange_error = None
        if d.get("type") == "USER":
            try:
                token = exchange_long_lived(tok)
                d2 = debug_token(token)
                if d2.get("is_valid"):
                    d = d2
                    kind = "long_lived"
                    print(f"[token] exchanged -> long-lived {mask(token)}: "
                          f"expires={human(d.get('expires_at') * 1000 if d.get('expires_at') else None)}")
            except Exception as e:
                exchange_error = str(e)
                print(f"[token] exchange FAILED: {exchange_error} (keeping original)")
        me = graph_me(token)
        rec = {
            "token": token,
            "kind": kind,
            "tokenType": d.get("type"),
            "appId": d.get("app_id"),
            "userId": d.get("user_id"),
            "scopes": d.get("scopes", []),
            "expiresAt": int(d["expires_at"] * 1000) if d.get("expires_at") else None,
            "dataAccessExpiresAt": int(d["data_access_expires_at"] * 1000) if d.get("data_access_expires_at") else None,
            "exchangeError": exchange_error,
            "updatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        if me.get("name"):
            rec["userName"] = me["name"]

        ok = cf_kv_put(META_TOKEN_KEY, json.dumps(rec))
        print(f"[kv] {META_TOKEN_KEY} <- {kind} token ({human(rec['expiresAt'])}): {'SAVED' if ok else 'FAILED'}")

        import shutil
        shutil.copy(TOKEN_FILE, TOKEN_FILE + ".bak")
        with open(TOKEN_FILE, "w") as f:
            f.write(token + "\n")
        print(f"[local] {TOKEN_FILE} updated (old -> .bak)")
    else:
        err = d.get("error", {}).get("message", "unknown")
        print(f"[token] main token INVALID/EXPIRED: {err} — NOT overwriting KV token record.")

    # 4. Inspect the WhatsApp token (informational + update if it is the same user token)
    try:
        wa = open(WA_TOKEN_FILE).read().strip()
        dw = debug_token(wa)
        same = wa == tok
        print(f"[token] whatsapp {mask(wa)}: is_valid={dw.get('is_valid')} type={dw.get('type')} "
              f"expires={human(dw.get('expires_at') * 1000 if dw.get('expires_at') else None)} same_as_main={same}")
        if dw.get("is_valid") and dw.get("type") == "USER" and rec:
            try:
                wa_ll = exchange_long_lived(wa)
                dw2 = debug_token(wa_ll)
                if dw2.get("is_valid"):
                    shutil_copy = open(WA_TOKEN_FILE).read()
                    with open(WA_TOKEN_FILE + ".bak", "w") as f:
                        f.write(shutil_copy)
                    with open(WA_TOKEN_FILE, "w") as f:
                        f.write(wa_ll + "\n")
                    print(f"[token] whatsapp exchanged -> long-lived {mask(wa_ll)} "
                          f"({human(dw2.get('expires_at') * 1000 if dw2.get('expires_at') else None)}), file updated")
            except Exception as e:
                print(f"[token] whatsapp exchange failed: {e}")
    except FileNotFoundError:
        print("[token] whatsapp token file missing")

    print("=== done ===")


if __name__ == "__main__":
    main()
