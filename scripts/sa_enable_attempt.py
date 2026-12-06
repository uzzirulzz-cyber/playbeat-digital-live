#!/usr/bin/env python3
"""Retry serviceusage with a full cloud-platform scope SA token.

The earlier probe minted the JWT with only the adsense.readonly scope, which
made serviceusage fail with 'insufficient authentication scopes' - that masked
whatever IAM permission the SA actually has. This script uses cloud-platform,
reads the real enablement state of the AdSense API on project 18573703566, and
attempts to enable it if the SA carries the permission.
"""
import base64
import json
import time
import urllib.request
import urllib.parse
import urllib.error
from pathlib import Path

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

SA_PATH = Path('/home/z/my-project/upload/gen-lang-client-0751379865-f131eee0937a.json')
PROJECT_ID = 'gen-lang-client-0751379865'
ADS = 'adsense.googleapis.com'


def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b'=').decode()


def mint(scope):
    sa = json.loads(SA_PATH.read_text())
    key = serialization.load_pem_private_key(sa['private_key'].encode(), password=None)
    now = int(time.time())
    header = b64url(json.dumps({'alg': 'RS256', 'typ': 'JWT'}).encode())
    claims = b64url(json.dumps({
        'iss': sa['client_email'],
        'scope': scope,
        'aud': sa['token_uri'],
        'iat': now,
        'exp': now + 3600,
    }).encode())
    signing_input = f'{header}.{claims}'.encode()
    sig = key.sign(signing_input, padding.PKCS1v15(), hashes.SHA256())
    jwt_token = f'{header}.{claims}.{b64url(sig)}'
    data = urllib.parse.urlencode({
        'grant_type': 'urn:ietf:params:oauth:grant-type:jwt-bearer',
        'assertion': jwt_token,
    }).encode()
    req = urllib.request.Request(sa['token_uri'], data=data,
                                 headers={'Content-Type': 'application/x-www-form-urlencoded'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())['access_token']


def call(method, url, token):
    req = urllib.request.Request(url, method=method,
                                 headers={'Authorization': f'Bearer {token}'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read())
        except Exception:
            return e.code, {'raw': e.read().decode(errors='replace')[:400]}


tok = mint('https://www.googleapis.com/auth/cloud-platform')
print('cloud-platform token minted OK')

code, body = call('GET',
                  f'https://serviceusage.googleapis.com/v1/projects/{PROJECT_ID}/services/{ADS}',
                  tok)
print(f'[get service state] HTTP {code}')
print(json.dumps(body, indent=2)[:900])

if code == 200 and body.get('state') == 'DISABLED':
    print()
    print('-> DISABLED, attempting :enable with the SA...')
    code2, body2 = call('POST',
                        f'https://serviceusage.googleapis.com/v1/projects/{PROJECT_ID}/services/{ADS}:enable',
                        tok)
    print(f'[enable] HTTP {code2}')
    print(json.dumps(body2, indent=2)[:900])
elif code == 200 and body.get('state') == 'ENABLED':
    print('-> already ENABLED, nothing to do')
else:
    print('-> cannot read state (permission denied): SA lacks IAM roles on this project')

# follow-up: AdSense accounts call with the adsense.readonly scope
tok2 = mint('https://www.googleapis.com/auth/adsense.readonly')
code3, body3 = call('GET', 'https://adsense.googleapis.com/v2/accounts', tok2)
print()
print(f'[adsense /v2/accounts after attempt] HTTP {code3}')
print(json.dumps(body3, indent=2)[:600])
