#!/usr/bin/env python3
"""Push the full Playbeat Digital catalog (6,520 products) to Google
Merchant Center via the Content API v2.1.

Auth (first match wins):
  1. OAuth refresh token   scripts/gshopping_token.json   (created by --auth)
  2. Service account JWT   upload/gen-lang-client-0365890093-*.json
     (works once the SA email is added as a Merchant Center user)

Usage:
  python3 scripts/google_shopping_push.py --auth            # one-time consent (fallback)
  python3 scripts/google_shopping_push.py --list-accounts
  python3 scripts/google_shopping_push.py --dry-run --limit 3
  python3 scripts/google_shopping_push.py --push            # auto-detect merchant id
  python3 scripts/google_shopping_push.py --push --merchant-id 1234567890

Products come from pb:catalog:v1 (/tmp/kv-catalog.json) — the same source
that powers playbeat.digital and /data/google-shopping-feed-*.xml.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import jwt

TOKEN_FILE = '/home/z/my-project/scripts/gshopping_token.json'
KV_CATALOG = '/tmp/kv-catalog.json'
PROGRESS_FILE = '/home/z/my-project/scripts/gshopping_progress.json'
SA_KEYS = [
    '/home/z/my-project/upload/gen-lang-client-0365890093-65dcca902fb6.json',
]
SCOPE = 'https://www.googleapis.com/auth/content'
TOKEN_URI = 'https://oauth2.googleapis.com/token'
AUTH_URI = 'https://accounts.google.com/o/oauth2/v2/auth'
API = 'https://shoppingcontent.googleapis.com/content/v2.1'
SITE = 'https://playbeat.digital'
BATCH_SIZE = 200


# ----------------------------------------------------------------- auth

def load_client():
    """Optional OAuth web client for the interactive fallback flow."""
    paths = [
        '/home/z/my-project/upload/client_secret_2_695434890624-8tr428gov5shfd113kjlkp5g7enbbulb.apps.googleusercontent.com (1).json',
    ]
    for path in paths:
        if os.path.exists(path):
            c = json.load(open(path))['web']
            redirect = next((u for u in c.get('redirect_uris', []) if 'firebaseapp' in u), None) \
                or (c.get('redirect_uris') or [None])[0]
            return c['client_id'], c['client_secret'], redirect
    return None


def auth_flow():
    client = load_client()
    if not client:
        sys.exit('No web client secret found for consent flow')
    client_id, client_secret, redirect = client
    params = {
        'client_id': client_id,
        'redirect_uri': redirect,
        'response_type': 'code',
        'scope': SCOPE,
        'access_type': 'offline',
        'prompt': 'consent',
    }
    print('\n1. Open this URL in your browser (use the Google account that\n'
          '   owns the Merchant Center) and approve access:\n')
    print(AUTH_URI + '?' + urllib.parse.urlencode(params))
    print('\n2. After approving you land on a Google/Firebase page — copy the\n'
          '   FULL URL from the address bar (it contains ?code=...) and paste it here.\n')
    pasted = input('Paste URL or code: ').strip()
    m = re.search(r'[?&]code=([^&\s]+)', pasted)
    code = m.group(1) if m else pasted
    res = post_form(TOKEN_URI, {
        'code': code, 'client_id': client_id, 'client_secret': client_secret,
        'redirect_uri': redirect, 'grant_type': 'authorization_code'})
    if 'refresh_token' not in res:
        sys.exit(f"Token exchange failed: {json.dumps(res)[:300]}")
    os.makedirs(os.path.dirname(TOKEN_FILE), exist_ok=True)
    with open(TOKEN_FILE, 'w') as f:
        json.dump({'kind': 'oauth_refresh', **res}, f)
    os.chmod(TOKEN_FILE, 0o600)
    print(f"\nOK — refresh token saved to {TOKEN_FILE}")


def post_form(url, params):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(params).encode(),
                                 headers={'Content-Type': 'application/x-www-form-urlencoded'})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=60).read().decode())
    except urllib.error.HTTPError as e:
        return {'_error': e.code, '_body': e.read().decode()[:300]}


def sa_access_token():
    for path in SA_KEYS:
        if not os.path.exists(path):
            continue
        sa = json.load(open(path))
        now = int(time.time())
        assertion = jwt.encode({'iss': sa['client_email'], 'scope': SCOPE,
                                'aud': TOKEN_URI, 'iat': now, 'exp': now + 3600},
                               sa['private_key'], algorithm='RS256')
        res = post_form(TOKEN_URI, {'grant_type': 'urn:ietf:params:oauth:grant-type:jwt-bearer',
                                    'assertion': assertion})
        if 'access_token' in res:
            return res['access_token'], sa['client_email']
    sys.exit('No service-account token available. Run --auth for the consent flow.')


def access_token():
    if os.path.exists(TOKEN_FILE):
        tok = json.load(open(TOKEN_FILE))
        if tok.get('kind') == 'oauth_refresh':
            client_id, client_secret, _ = load_client()
            res = post_form(TOKEN_URI, {
                'client_id': client_id, 'client_secret': client_secret,
                'refresh_token': tok['refresh_token'], 'grant_type': 'refresh_token'})
            if 'access_token' in res:
                return res['access_token'], 'oauth-user'
            print(f"refresh failed ({res.get('_error')}), falling back to SA")
    return sa_access_token()


# ----------------------------------------------------------------- http

def call(url, token, method='GET', body=None, retries=3):
    for attempt in range(retries):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(url, data=data, method=method, headers={
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'})
        try:
            raw = urllib.request.urlopen(req, timeout=120).read().decode()
            return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as e:
            payload = e.read().decode()[:400]
            if e.code in (429, 500, 503) and attempt < retries - 1:
                time.sleep(20 * (attempt + 1))
                continue
            return {'_error': e.code, '_body': payload}
    return {'_error': 'unreachable'}


# ----------------------------------------------------------------- catalog

def load_products():
    state = json.load(open(KV_CATALOG))
    out = []
    for p in state.get('digitalProducts', []):
        if p.get('published') is False or p.get('supplierVerified') is not True:
            continue
        if float(p.get('priceUsd') or 0) <= 0:
            continue
        out.append(p)
    return out


def product_body(p):
    code = p.get('publicCode') or p.get('sku')
    title = p['name']
    platform = (p.get('platform') or '').strip()
    if platform and platform.lower() not in title.lower():
        title = f"{title} ({platform})"
    desc = re.sub(r'<[^>]+>', ' ', p.get('description') or '')
    desc = re.sub(r'\s+', ' ', desc).strip()
    avail = 'in stock' if int(p.get('stockCount') or 0) > 0 else 'out of stock'
    return {
        'offerId': code,
        'title': title[:150],
        'description': desc[:5000],
        'link': f"{SITE}/product/{code}",
        'imageLink': p.get('imageUrl'),
        'availability': avail,
        'condition': 'new',
        'identifierExists': False,
        'productTypes': [p.get('category') or 'Digital Goods'],
        'contentLanguage': 'en',
        'targetCountry': 'US',
        'channel': 'online',
        'price': {'value': f"{float(p.get('priceUsd')):.2f}", 'currency': 'USD'},
        'customLabels': [platform, 'Instant Digital Delivery'],
    }


def fingerprint(b):
    return json.dumps({k: b[k] for k in ['title', 'description', 'link', 'imageLink',
                                         'availability', 'price']}, sort_keys=True)


# ----------------------------------------------------------------- api ops

def authinfo(token):
    return call(f'{API}/accounts/authinfo', token)


def list_existing(token, merchant_id):
    existing = {}
    page = None
    while True:
        url = f'{API}/{merchant_id}/products?maxResults=250' + (f'&pageToken={page}' if page else '')
        res = call(url, token)
        if '_error' in res:
            raise RuntimeError(f"list products failed: {res}")
        for p in res.get('resources', []):
            existing[p.get('offerId')] = p
        page = res.get('nextPageToken')
        if not page:
            break
    return existing


def batch_upsert(token, merchant_id, inserts, updates):
    """inserts: [(offerId, body)], updates: [(productId, body)]"""
    entries = []
    for i, (_, body) in enumerate(inserts):
        entries.append({'batchId': len(entries), 'merchantId': merchant_id,
                        'method': 'insert', 'product': body})
    for pid, body in updates:
        entries.append({'batchId': len(entries), 'merchantId': merchant_id,
                        'method': 'update', 'productId': pid, 'product': body})
    ok, fails = 0, []
    for start in range(0, len(entries), BATCH_SIZE):
        chunk = entries[start:start + BATCH_SIZE]
        for e in chunk:
            e['batchId'] = chunk.index(e)
        res = call(f'{API}/products/batch', token, method='POST', body={'entries': chunk})
        if '_error' in res:
            fails.append(('batch', res['_error'], res.get('_body', '')))
            continue
        for entry in res.get('entries', []):
            err = entry.get('error')
            if err:
                fails.append((entry.get('batchId'), err.get('code'),
                              '; '.join(m.get('message', '') for m in err.get('errors', []))[:180]))
            else:
                ok += 1
        print(f"  batch {start // BATCH_SIZE + 1}: ok={ok} fail={len(fails)}")
        time.sleep(1.5)
    return ok, fails


# ----------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--auth', action='store_true')
    ap.add_argument('--list-accounts', action='store_true')
    ap.add_argument('--push', action='store_true')
    ap.add_argument('--merchant-id')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--limit', type=int)
    args = ap.parse_args()

    if args.auth:
        auth_flow()
        return

    if not args.push and not args.dry_run:
        ap.print_help()
        return

    products = load_products()
    if args.limit:
        products = products[:args.limit]
    print(f"catalog: {len(products)} sellable products")

    if args.dry_run:
        for p in products[:3]:
            print(json.dumps(product_body(p), indent=1)[:700])
        print(f"... total {len(products)} payloads ready")
        return

    token, who = access_token()
    print(f"auth: {who}")

    if args.list_accounts:
        res = authinfo(token)
        if '_error' in res:
            print(f"authinfo failed: HTTP {res['_error']}: {res.get('_body', '')[:300]}")
            return
        accs = res.get('accountIdentifiers') or []
        if not accs:
            print('NO Merchant Center accounts are linked to this identity yet.')
            print('Fix (2 minutes): merchants.google.com -> Settings -> People ->')
            print('  Add user -> paste the service-account email printed below -> role Admin.')
            print(f"  SA email: {json.load(open(SA_KEYS[0]))['client_email']}")
            print('Or run --auth to consent as your own Google account instead.')
            return
        for a in accs:
            print(f"merchantId: {a.get('merchantId')}  (aggregatorId: {a.get('aggregatorId')})")
        return

    mid = args.merchant_id
    if not mid:
        res = authinfo(token)
        accs = res.get('accountIdentifiers') or []
        if '_error' in res or not accs:
            print(f"Cannot auto-detect merchant id ({json.dumps(res)[:200]})")
            print('Run --list-accounts; if no accounts are linked, see the')
            print('Merchant Center user instructions in --list-accounts output.')
            sys.exit(1)
        mid = accs[0]['merchantId']
        print(f"using merchantId {mid}")
    mid = str(mid)

    print('listing existing products...')
    existing = list_existing(token, mid)
    print(f"existing in Merchant Center: {len(existing)}")

    inserts, updates, unchanged = [], [], 0
    for p in products:
        body = product_body(p)
        cur = existing.get(body['offerId'])
        if not cur:
            inserts.append((body['offerId'], body))
        else:
            cur_fp = json.dumps({k: cur.get(k) for k in
                                 ['title', 'description', 'link', 'imageLink',
                                  'availability', 'price']}, sort_keys=True)
            if cur_fp != fingerprint(body):
                updates.append((cur['id'], body))
            else:
                unchanged += 1
    print(f"to insert: {len(inserts)} | to update: {len(updates)} | unchanged: {unchanged}")

    if not inserts and not updates:
        print('Merchant Center already matches the catalog — nothing to do.')
        return
    ok, fails = batch_upsert(token, mid, inserts, updates)
    print(f"DONE ok={ok} fail={len(fails)}")
    for f in fails[:20]:
        print('  FAIL', f)
    if fails:
        with open('/home/z/my-project/scripts/gshopping_failures.json', 'w') as fh:
            json.dump(fails, fh, indent=1)


if __name__ == '__main__':
    main()
