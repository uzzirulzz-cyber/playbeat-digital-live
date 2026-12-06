#!/usr/bin/env python3
"""E2E test of the customer account area + checkout attach on playbeat.digital.

Covers:
 1. /account without session           -> 302 /login?next=%2Faccount
 2. Firebase sign-in (test account)    -> verify -> session cookie
 3. GET /account with session          -> 200 rendered page
 4. GET  /api/account/profile          -> defaults
 5. POST /api/account/profile          -> displayName/phone saved + merged
 6. POST /api/account/notifications    -> prefs saved
 7. GET  /api/account/sessions         -> >=1, current flagged
 8. second session                     -> 2 sessions
 9. POST revoke-others                 -> other session dead
10. POST /api/orders/manual (signed in)-> customerUid auto-attached
11. GET /api/account/orders            -> order visible
12. admin cleanup                      -> delete test order
"""
import json
import time
import urllib.error
import urllib.request

KEY = open('/home/z/my-project/scripts/firebase_api_key.txt').read().strip()
BASE = 'https://playbeat.digital'
EMAIL = 'pb-autotest-20261124@playbeat.digital'
PASSWORD = 'PbTest!20261124x'
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'}


def req(url, body=None, method=None, cookies=None, headers=None, follow=False):
    h = dict(UA)
    if body is not None:
        h['Content-Type'] = 'application/json'
    if cookies:
        h['Cookie'] = cookies
    if headers:
        h.update(headers)
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(url, data=data, method=method, headers=h)
    opener = urllib.request.build_opener(NoRedirect()) if not follow else urllib.request.build_opener()
    try:
        with opener.open(r, timeout=30) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def jbody(raw):
    try:
        return json.loads(raw.decode(errors='replace'))
    except Exception:
        return {}


failures = []


def check(label, cond, detail=''):
    print(('PASS  ' if cond else 'FAIL  ') + label + ('  ' + str(detail)[:160] if detail and not cond else ''))
    if not cond:
        failures.append(label)


# 1. /account without session -> 302
code, hdrs, _ = req(BASE + '/account')
check('/account anon -> 302', code == 302, code)
check('/account anon -> Location /login?next', '/login?next=%2Faccount' in str(hdrs.get('Location', '')), hdrs.get('Location'))

# 2. sign in -> two sessions
tok = jbody(req('https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=' + KEY,
                {'email': EMAIL, 'password': PASSWORD, 'returnSecureToken': True})[2])[1].get('idToken') if False else None
code, _, raw = req('https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=' + KEY,
                   {'email': EMAIL, 'password': PASSWORD, 'returnSecureToken': True})
fb = jbody(raw)
check('Firebase signInWithPassword', code == 200 and fb.get('idToken'), code)
UID = fb.get('localId', '')
code, hdrs, raw = req(BASE + '/api/auth/verify', {'idToken': fb['idToken']}, method='POST')
v1 = jbody(raw)
set_cookie_1 = str(hdrs.get('Set-Cookie', ''))
c1 = set_cookie_1.split(';')[0] if 'pb_auth=' in set_cookie_1 else ''
check('verify session 1', code == 200 and v1.get('ok') and c1, code)

code, hdrs, raw = req(BASE + '/api/auth/verify', {'idToken': fb['idToken']}, method='POST')
set_cookie_2 = str(hdrs.get('Set-Cookie', ''))
c2 = set_cookie_2.split(';')[0] if 'pb_auth=' in set_cookie_2 else ''
check('verify session 2', code == 200 and c2 and c2 != c1, code)
time.sleep(8)  # KV cross-colo propagation for fresh session keys

# 3. /account with session -> 200 + content
code, _, raw = req(BASE + '/account', cookies=c1)
html = raw.decode(errors='replace')
check('/account signed in -> 200', code == 200, code)
check('/account renders user', EMAIL in html and 'Account settings' in html, 'missing content')

# 4. profile defaults
code, _, raw = req(BASE + '/api/account/profile', cookies=c1)
p = jbody(raw)
check('GET profile', code == 200 and p.get('ok') and p['user']['email'] == EMAIL, p)
check('profile prefs defaults', p.get('user', {}).get('prefs', {}).get('orderUpdates') is True, p.get('user', {}).get('prefs'))

# 5. save profile
code, _, raw = req(BASE + '/api/account/profile', {'displayName': 'PB Test User', 'phone': '+15550001111'}, method='POST', cookies=c1)
p2 = jbody(raw)
check('POST profile', code == 200 and p2.get('user', {}).get('displayName') == 'PB Test User', p2)
code, _, raw = req(BASE + '/api/auth/me', cookies=c1)
me = jbody(raw)
check('me merged displayName', me.get('user', {}).get('displayName') == 'PB Test User', me.get('user'))

# 6. notifications
code, _, raw = req(BASE + '/api/account/notifications', {'productNews': True}, method='POST', cookies=c1)
n = jbody(raw)
check('POST notifications', code == 200 and n.get('prefs', {}).get('productNews') is True, n)

# 7. sessions list
code, _, raw = req(BASE + '/api/account/sessions', cookies=c1)
s = jbody(raw)
check('GET sessions (>=2 entries)', code == 200 and len(s.get('sessions', [])) >= 2, s.get('sessions'))
cur_flags = [x.get('current') for x in s.get('sessions', [])]
check('exactly one current session', cur_flags.count(True) == 1, cur_flags)

# 9. revoke others (from session 1 kills session 2)
code, _, raw = req(BASE + '/api/account/sessions/revoke-others', {}, method='POST', cookies=c1)
rv = jbody(raw)
check('revoke-others (>=1)', code == 200 and rv.get('revoked', 0) >= 1, rv)
code, _, raw = req(BASE + '/api/auth/me', cookies=c2)
check('session 2 dead after revoke', code == 401, code)
code, _, raw = req(BASE + '/api/auth/me', cookies=c1)
check('session 1 alive after revoke', code == 200, code)

# 10. checkout order attach
code, _, raw = req(BASE + '/api/storefront/catalog')
cat = jbody(raw)
sku = None
for k, v in cat.items():
    if isinstance(v, list):
        for prod in v:
            if isinstance(prod, dict) and prod.get('sku'):
                sku = prod['sku']
                break
    if sku:
        break
check('catalog has a sku', bool(sku), str(cat)[:120])

if sku:
    code, _, raw = req(BASE + '/api/orders/manual',
                       {'items': [{'sku': sku, 'quantity': 1}], 'customerEmail': EMAIL,
                        'manualChannel': 'Bank Transfer (IBAN)', 'currency': 'USD'},
                       method='POST', cookies=c1)
    o = jbody(raw)
    order = o.get('order', {})
    check('manual order created (session attached)', code == 201 and order.get('orderId'), (code, o))
    check('customerUid auto-attached from session', order.get('customerUid') == UID, order.get('customerUid'))

    # 11. account orders shows it
    code, _, raw = req(BASE + '/api/account/orders', cookies=c1)
    ao = jbody(raw)
    ids = [x.get('orderId') for x in ao.get('orders', [])]
    check('account orders contains order', order.get('orderId') in ids, ids)

    # 12. cleanup via admin
    code, _, raw = req(BASE + '/api/admin/login', {'password': ''}, method='POST')
    adm = jbody(raw)
    tok_adm = adm.get('token', '')
    code, _, raw = req(BASE + '/api/orders/' + order.get('orderId', ''), None, method='DELETE',
                       headers={'Authorization': 'Bearer ' + tok_adm})
    check('admin cleanup of test order', code in (200, 204), code)

print()
print('RESULT: ' + ('ALL PASSED' if not failures else 'FAILURES: ' + '; '.join(failures)))
