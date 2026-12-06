#!/usr/bin/env python3
"""Verify the uploaded Google service account: mint an RS256 JWT access token
and probe the AdSense Management API + API enablement state on its project.

Prints only identity info and API responses - never the private key.
"""
import base64
import json
import time
from pathlib import Path

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

SA_PATH = Path('/home/z/my-project/upload/gen-lang-client-0751379865-f131eee0937a.json')
SCOPE = 'https://www.googleapis.com/auth/adsense.readonly'

sa = json.loads(SA_PATH.read_text())
print('SA:', sa['client_email'])
print('project:', sa['project_id'])
print('token_uri:', sa['token_uri'])

key = serialization.load_pem_private_key(sa['private_key'].encode(), password=None)

def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b'=').decode()

now = int(time.time())
header = b64url(json.dumps({'alg': 'RS256', 'typ': 'JWT'}).encode())
claims = b64url(json.dumps({
    'iss': sa['client_email'],
    'scope': SCOPE,
    'aud': sa['token_uri'],
    'iat': now,
    'exp': now + 3600,
}).encode())
signing_input = f'{header}.{claims}'.encode()
sig = key.sign(signing_input, padding.PKCS1v15(), hashes.SHA256())
jwt_token = f'{header}.{claims}.{b64url(sig)}'

import urllib.request
import urllib.parse

data = urllib.parse.urlencode({
    'grant_type': 'urn:ietf:params:oauth:grant-type:jwt-bearer',
    'assertion': jwt_token,
}).encode()
req = urllib.request.Request(sa['token_uri'], data=data,
                             headers={'Content-Type': 'application/x-www-form-urlencoded'})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        tok = json.loads(r.read())
    print('TOKEN MINT: OK  expires_in:', tok.get('expires_in'), 'type:', tok.get('token_type'))
except urllib.error.HTTPError as e:
    print('TOKEN MINT FAILED:', e.code, e.read().decode()[:500])
    raise SystemExit(1)

access = tok['access_token']

def get(url):
    req = urllib.request.Request(url, headers={'Authorization': f'Bearer {access}'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read())
        except Exception:
            return e.code, {}

print()
print('--- AdSense Management API probe: GET /v2/accounts ---')
code, body = get('https://adsense.googleapis.com/v2/accounts')
print('HTTP', code)
print(json.dumps(body, indent=2)[:1200])

print()
print('--- API enablement state on project (serviceusage) ---')
for svc in ['adsense.googleapis.com', 'content.googleapis.com']:
    code, body = get(f"https://serviceusage.googleapis.com/v1/projects/{sa['project_id']}/services/{svc}")
    state = body.get('state', body.get('error', {}).get('message', f'HTTP {code}'))
    print(f'{svc}: {state}')
