#!/usr/bin/env python3
"""Push the reordered Playbeat catalog into the live Cloudflare KV key
pb:catalog:v1 while preserving service inquiries and any other live state."""

import json
import re
import sys
import urllib.request
from pathlib import Path

REPO = Path('/home/z/my-project/creed-repo')
ACCOUNT_ID = '334b708ffc14a0b4d48ebfa47634b423'
NAMESPACE_ID = 'bcc870e4a4b24a08b7b110a1c86a7b3e'
CATALOG_KEY = 'pb:catalog:v1'
TOKEN_FILE = Path('/home/z/my-project/upload/New Text Document.txt')

API = f'https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/storage/kv/namespaces/{NAMESPACE_ID}/values/{urllib.parse.quote(CATALOG_KEY, safe="")}'


def load_token() -> str:
    m = re.search(r'cfat_[A-Za-z0-9]+', TOKEN_FILE.read_text(errors='ignore'))
    if not m:
        sys.exit('Cloudflare API token not found in upload file')
    return m.group(0)


def kv_get(token: str):
    req = urllib.request.Request(API, headers={'Authorization': f'Bearer {token}'})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise


def kv_put(token: str, value: str):
    req = urllib.request.Request(
        API,
        data=value.encode('utf-8'),
        method='PUT',
        headers={'Authorization': f'Bearer {token}', 'Content-Type': 'text/plain'},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        body = json.loads(resp.read().decode())
        if not body.get('success'):
            raise RuntimeError(f'KV PUT failed: {body}')


def main():
    token = load_token()
    local = json.loads((REPO / 'data' / 'playbeat-catalog.json').read_text())

    current = kv_get(token)
    if current is None:
        print('KV key missing — will seed from local catalog')
        current = dict(local)

    merged = dict(current)
    merged['digitalProducts'] = local['digitalProducts']
    # keep other sections in sync with the local catalog when live KV lacks them
    for field in ('businessServices', 'liveTvChannels', 'liveTvPlans'):
        if not merged.get(field):
            merged[field] = local.get(field, [])
    merged['liveTvCatalogVersion'] = merged.get('liveTvCatalogVersion') or local.get('liveTvCatalogVersion')
    merged['lastPublishedSyncAt'] = merged.get('lastPublishedSyncAt') or local.get('lastPublishedSyncAt')

    print('KV before:', {
        'products': len(current.get('digitalProducts', [])),
        'services': len(current.get('businessServices', [])),
        'channels': len(current.get('liveTvChannels', [])),
        'plans': len(current.get('liveTvPlans', [])),
        'inquiries': len(current.get('serviceInquiries', [])),
    })
    print('KV after :', {
        'products': len(merged['digitalProducts']),
        'services': len(merged['businessServices']),
        'channels': len(merged['liveTvChannels']),
        'plans': len(merged['liveTvPlans']),
        'inquiries': len(merged['serviceInquiries']),
    })
    print('first product live KV will serve:', merged['digitalProducts'][0]['name'])

    kv_put(token, json.dumps(merged, ensure_ascii=False, separators=(',', ':')))
    print('KV PUT OK — pb:catalog:v1 updated with reordered catalog')


if __name__ == '__main__':
    main()
