#!/usr/bin/env python3
"""Verify candidate tokens as Cloudflare ACCOUNT-owned tokens, then read zone DNS.
Never prints tokens. Account/zone IDs and DNS record contents are not secrets."""
import json
import urllib.request

BASE = "/home/z/my-project/scripts"
ACCOUNT_ID = open(f"{BASE}/sync_kv_catalog.py").read().split("ACCOUNT_ID = '")[1].split("'")[0]
ZONE_ID = open(f"{BASE}/pb_zone_id.txt").read().strip()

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
    ("cf-account-20261128", f"{BASE}/cf_token_334b708f.txt"),
    ("cf-20261120", f"{BASE}/cf_token.txt"),
]

print(f"account: …{ACCOUNT_ID[-6:]}  zone: …{ZONE_ID[-6:]}")
working = None
for name, path in CANDIDATES:
    t = open(path).read().strip()
    code, j = cf("GET", f"/accounts/{ACCOUNT_ID}/tokens/verify", t)
    res = j.get("result") or {}
    print(f"[{name}] account-token verify: HTTP {code} success={j.get('success')} "
          f"status={res.get('status')} errors={j.get('errors')}")
    if code == 200 and j.get("success"):
        working = (name, t, res)

if not working:
    print("\nNO WORKING ACCOUNT TOKEN EITHER")
else:
    name, t, res = working
    print(f"\n>>> WORKING ACCOUNT TOKEN: [{name}] status={res.get('status')}")
    code, j = cf("GET", f"/zones/{ZONE_ID}", t)
    zr = j.get("result") or {}
    print(f"zone fetch: HTTP {code} name={zr.get('name')!r} errors={j.get('errors')}")
    if code == 200:
        code, j = cf("GET", f"/zones/{ZONE_ID}/dns_records?per_page=200", t)
        recs = j.get("result") or []
        print(f"dns_records: HTTP {code} count={len(recs)}")
        for r in recs:
            c = r["content"]
            print(f"  - id={r['id'][:8]}… {r['type']:6} {r['name'][:44]:44} "
                  f"{(c if len(c) <= 60 else c[:57] + '…')}")
