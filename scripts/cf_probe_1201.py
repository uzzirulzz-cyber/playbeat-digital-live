#!/usr/bin/env python3
"""Probe the PlayBeat Cloudflare setup (non-secret output only):
verify API token, list zone, worker routes, worker script names, KV namespaces."""
import json
import urllib.request
import urllib.error

TOKENS = [open('/home/z/my-project/scripts/cf_token.txt').read().strip(),
          open('/home/z/my-project/scripts/cf_token_334b708f.txt').read().strip()]
BASE = 'https://api.cloudflare.com/client/v4'


def api(path, method='GET', body=None, token=None):
    req = urllib.request.Request(BASE + path, method=method,
                                 headers={'Authorization': f'Bearer {token}',
                                          'Content-Type': 'application/json'},
                                 data=json.dumps(body).encode() if body else None)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


TOKEN = None
for t in TOKENS:
    try:
        v = api('/user/tokens/verify', token=t)
        print('token verify:', v.get('success'), '-', v.get('result', {}).get('status'))
        TOKEN = t
        break
    except urllib.error.HTTPError as e:
        print(f'token …{t[-6:]}: HTTP {e.code} (invalid or scope-limited)')

if TOKEN is None:
    raise SystemExit('no working token')

zones = api('/zones?per_page=50').get('result', [])
for z in zones:
    print(f"zone: {z['name']} id={z['id'][:8]}… status={z['status']}")

for z in zones:
    zid = z['id']
    routes = api(f'/zones/{zid}/workers/routes').get('result', [])
    print(f"routes on {z['name']}: {len(routes)}")
    for rt in routes:
        print(f"  {rt.get('pattern')}  ->  script={rt.get('script')}")

acct = api('/accounts?per_page=5').get('result', [])
for a in acct:
    print(f"account: {a['name']} id={a['id'][:8]}…")
    kvs = api(f'/accounts/{a["id"]}/storage/kv/namespaces?per_page=25').get('result', [])
    for ns in kvs:
        print(f"  KV: {ns['title']}  id={ns['id'][:8]}…")
