#!/usr/bin/env python3
"""End-to-end test of the Firebase auth chain on playbeat.digital:
1. Create a test account via Identity Toolkit (Firebase SDK equivalent)
2. POST the real ID token to /api/auth/verify -> expect 200 + session cookie
3. GET /api/auth/me with cookie -> expect user
4. POST /api/auth/logout -> expect 200
5. GET /api/auth/me again -> expect 401
"""
import http.cookiejar
import json
import urllib.error
import urllib.request

KEY = open('/home/z/my-project/scripts/firebase_api_key.txt').read().strip()
BASE = 'https://playbeat.digital'
EMAIL = 'pb-autotest-20261124@playbeat.digital'
PASSWORD = 'PbTest!20261124x'

cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))


def req(name, url, body=None, method=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(url, data=data, method=method,
                               headers={'Content-Type': 'application/json'} if body is not None else {})
    try:
        with opener.open(r, timeout=30) as resp:
            code, raw = resp.status, resp.read()
    except urllib.error.HTTPError as e:
        code, raw = e.code, e.read()
    print(f'[{name}] HTTP {code}: {raw.decode(errors="replace")[:220]}')
    return code, json.loads(raw) if raw.startswith(b'{') else {}


# 1. create test account (same call the Firebase SDK makes for email sign-up);
#    if it already exists from a previous run, sign in with password instead.
code, signup = req('signUp (create test account)',
                   'https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=' + KEY,
                   {'email': EMAIL, 'password': PASSWORD, 'returnSecureToken': True})
if code != 200 and 'EMAIL_EXISTS' in str(signup):
    code, signup = req('signInWithPassword (account exists)',
                       'https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=' + KEY,
                       {'email': EMAIL, 'password': PASSWORD, 'returnSecureToken': True})
if code != 200:
    raise SystemExit('signUp failed - aborting e2e test')
id_token = signup['idToken']
print(f'account ready: localId={signup["localId"][:12]}..., idToken len={len(id_token)}')
print()

# 2. verify -> session cookie
code, ver = req('POST /api/auth/verify', BASE + '/api/auth/verify', {'idToken': id_token})
assert code == 200 and ver.get('ok'), 'verify failed'
print('cookies:', [c.name for c in cj])
print()

# 3. me with cookie
code, me = req('GET /api/auth/me', BASE + '/api/auth/me')
assert code == 200 and me['ok'] and me['user']['email'] == EMAIL, 'me failed'
print()

# 4. logout
code, out = req('POST /api/auth/logout', BASE + '/api/auth/logout', {})
assert code == 200 and out['ok'], 'logout failed'
print()

# 5. me after logout
code, me2 = req('GET /api/auth/me', BASE + '/api/auth/me')
assert code == 401, 'session should be gone'
print()
print('E2E RESULT: ALL 5 STEPS PASSED')
