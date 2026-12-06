#!/usr/bin/env python3
"""Probe every uploaded Google service-account key for Content API (Merchant
Center) access. Non-interactive: signs a JWT, exchanges it for an access
token, then calls Content API v2.1 authenticateduser.

Run: python3 scripts/gshopping_sa_probe.py
"""
import json
import time
import urllib.parse
import urllib.request

import jwt

KEYS = [
    '/home/z/my-project/upload/gen-lang-client-0365890093-65dcca902fb6.json',
    '/home/z/my-project/upload/gen-lang-client-0751379865-f131eee0937a.json',
    '/home/z/my-project/upload/gen-lang-client-0751379865-ad2bcf260871.json',
    '/home/z/my-project/upload/gen-lang-client-0751379865-85320fab6477.json',
]
SCOPE = 'https://www.googleapis.com/auth/content'
TOKEN_URI = 'https://oauth2.googleapis.com/token'
AUTHUSER = 'https://shoppingcontent.googleapis.com/content/v2.1/accounts/authinfo'


def post_form(url, params):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(params).encode(),
                                 headers={'Content-Type': 'application/x-www-form-urlencoded'})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
    except urllib.error.HTTPError as e:
        return {'_http_error': e.code, '_body': e.read().decode()[:400]}


def get_json(url, token):
    req = urllib.request.Request(url, headers={'Authorization': f'Bearer {token}'})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
    except urllib.error.HTTPError as e:
        return {'_http_error': e.code, '_body': e.read().decode()[:500]}


def probe(path):
    sa = json.load(open(path))
    email = sa['client_email']
    now = int(time.time())
    assertion = jwt.encode({
        'iss': email,
        'scope': SCOPE,
        'aud': TOKEN_URI,
        'iat': now,
        'exp': now + 3600,
    }, sa['private_key'], algorithm='RS256')
    tok = post_form(TOKEN_URI, {
        'grant_type': 'urn:ietf:params:oauth:grant-type:jwt-bearer',
        'assertion': assertion,
    })
    print(f"== {email} (key {path.rsplit('/', 1)[-1]})")
    if 'access_token' not in tok:
        print('   token exchange FAILED:', json.dumps(tok)[:300])
        return
    print('   token exchange OK (scope granted:', tok.get('scope', '?')[:120] + ')')
    res = get_json(AUTHUSER, tok['access_token'])
    if '_http_error' in res:
        print(f"   authenticateduser HTTP {res['_http_error']}: {res.get('_body', '')[:400]}")
    else:
        accs = res.get('resources', [])
        print(f"   Merchant Center accounts visible: {len(accs)}")
        for a in accs:
            print(f"   -> id={a.get('id')} name={a.get('name')!r} website={a.get('websiteUrl')}")
        # save the working token for reuse
        out = '/home/z/my-project/scripts/gshopping_sa_token.json'
        with open(out, 'w') as f:
            json.dump({'key_file': path, 'email': email,
                       'access_token': tok['access_token'],
                       'expires_in': tok.get('expires_in'),
                       'accounts': accs}, f)
        import os
        os.chmod(out, 0o600)
        print(f"   saved working token -> {out}")


if __name__ == '__main__':
    for k in KEYS:
        try:
            probe(k)
        except Exception as e:
            print(f"== {k}: EXCEPTION {type(e).__name__}: {e}")
        print()
