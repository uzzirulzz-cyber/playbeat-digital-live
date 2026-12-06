#!/usr/bin/env python3
"""Identify owner-supplied token + existing CF tokens against the Cloudflare API.
Never prints tokens — only fingerprints, status codes, permission scopes, and
public DNS record data."""
import json
import urllib.request

BASE = "/home/z/my-project/scripts"

def load(p):
    t = open(p, encoding="utf-8").read().strip()
    return t

def fp(t):
    return (t[:4] + "…" + t[-4:] + f" len={len(t)}") if t else "(empty)"

def cf(method, path, token, payload=None):
    url = f"https://api.cloudflare.com/client/v4{path}"
    data = json.dumps(payload).encode() if payload else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode())
        except Exception:
            return e.code, {}

CANDIDATES = [
    ("owner-20261129", f"{BASE}/token_owner_20261129.txt"),
    ("cf-20261128 (334b708f)", f"{BASE}/cf_token_334b708f.txt"),
    ("cf-20261120", f"{BASE}/cf_token.txt"),
]

good = None
for name, path in CANDIDATES:
    t = load(path)
    print(f"\n=== candidate [{name}] {fp(t)} ===")
    code, j = cf("GET", "/user/tokens/verify", t)
    ok = code == 200 and j.get("success")
    print(f"  verify: HTTP {code} success={j.get('success')} "
          f"status={ (j.get('result') or {}).get('status') } "
          f"errors={j.get('errors')}")
    if ok:
        good = (name, t)
        # permission scopes
        code2, j2 = cf("GET", "/user/tokens/verify", t)  # verify again is cheap
        # try zone list
        code3, j3 = cf("GET", "/zones?per_page=50", t)
        if code3 == 200 and j3.get("success"):
            zones = [(z["name"], z["id"]) for z in j3.get("result", [])]
            print(f"  zones visible: {zones}")
        else:
            print(f"  zones list: HTTP {code3} errors={j3.get('errors')}")
    if good:
        break

if not good:
    print("\nNO WORKING CF TOKEN — will need another route")
else:
    name, t = good
    print(f"\n>>> usable token: [{name}]")
    # zone id on file
    zid = load(f"{BASE}/pb_zone_id.txt").strip()
    print(f"zone-id on file: {zid[:6]}…{zid[-4:]} len={len(zid)}")
    code, j = cf("GET", f"/zones/{zid}", t)
    print(f"zone lookup: HTTP {code} name={(j.get('result') or {}).get('name')!r} "
          f"errors={j.get('errors')}")
    if code == 200:
        code, j = cf("GET", f"/zones/{zid}/dns_records?per_page=100", t)
        print(f"dns_records: HTTP {code} count={len((j.get('result') or []))}")
        for r in (j.get("result") or []):
            c = r["content"]
            c_show = c if len(c) <= 60 else c[:57] + "…"
            print(f"  - {r['type']:6} {r['name']:44.44} {c_show}")
