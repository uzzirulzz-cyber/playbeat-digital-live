#!/usr/bin/env python3
"""Try to enable the Content API for Shopping on the service-account projects
via the Service Usage API (using the SA's own credentials). If enablement
succeeds, poll accounts.authinfo until the API propagates and report any
Merchant Center accounts linked to the SA.

Run: python3 scripts/gshopping_enable_api.py
"""
import json
import time
import urllib.parse
import urllib.request

import jwt

KEY = '/home/z/my-project/upload/gen-lang-client-0365890093-65dcca902fb6.json'
PROJECTS = ['695434890624', '18573703566']
SERVICE = 'shoppingcontent.googleapis.com'
TOKEN_URI = 'https://oauth2.googleapis.com/token'
AUTHINFO = 'https://shoppingcontent.googleapis.com/content/v2.1/accounts/authinfo'


def mint(sa, scope):
    now = int(time.time())
    assertion = jwt.encode({'iss': sa['client_email'], 'scope': scope,
                            'aud': TOKEN_URI, 'iat': now, 'exp': now + 3600},
                           sa['private_key'], algorithm='RS256')
    req = urllib.request.Request(TOKEN_URI, data=urllib.parse.urlencode({
        'grant_type': 'urn:ietf:params:oauth:grant-type:jwt-bearer',
        'assertion': assertion}).encode(),
        headers={'Content-Type': 'application/x-www-form-urlencoded'})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
    except urllib.error.HTTPError as e:
        return {'_error': e.code, '_body': e.read().decode()[:300]}


def call(url, token, method='GET', body=None):
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'})
    try:
        raw = urllib.request.urlopen(req, timeout=30).read().decode()
        return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        return {'_error': e.code, '_body': e.read().decode()[:400]}


def main():
    sa = json.load(open(KEY))
    cp = mint(sa, 'https://www.googleapis.com/auth/cloud-platform')
    if 'access_token' not in cp:
        print('cloud-platform token FAILED:', cp)
        return
    print('cloud-platform token OK')
    for pid in PROJECTS:
        url = f'https://serviceusage.googleapis.com/v1/projects/{pid}/services/{SERVICE}:enable'
        res = call(url, cp['access_token'], method='POST')
        if '_error' in res:
            print(f"enable on {pid}: HTTP {res['_error']} -> {res.get('_body', '')[:220]}")
        else:
            state = res.get('state', json.dumps(res)[:200])
            print(f"enable on {pid}: OK state={state}")
    print('\npolling accounts.authinfo for MC accounts...')
    content = mint(sa, 'https://www.googleapis.com/auth/content')
    if 'access_token' not in content:
        print('content token FAILED:', content)
        return
    for attempt in range(8):
        res = call(AUTHINFO, content['access_token'])
        if '_error' in res:
            print(f"  attempt {attempt + 1}: HTTP {res['_error']} {res.get('_body', '')[:150]}")
        else:
            accs = res.get('accountIdentifiers') or res.get('accounts') or []
            print(f"  attempt {attempt + 1}: 200 -> {json.dumps(res)[:400]}")
            if accs:
                out = '/home/z/my-project/scripts/gshopping_sa_token.json'
                with open(out, 'w') as f:
                    json.dump({'key_file': KEY, 'email': sa['client_email'],
                               'access_token': content['access_token'],
                               'authinfo': res}, f)
                import os
                os.chmod(out, 0o600)
                print(f"  saved -> {out}")
                return
        time.sleep(15)


if __name__ == '__main__':
    main()
