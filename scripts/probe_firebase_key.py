#!/usr/bin/env python3
"""Probe the Firebase Web API key.

Goals: 1) project number/id, 2) which Identity Toolkit providers are enabled.
Never prints the key.
"""
import json
import urllib.request
import urllib.error

KEY = open('/home/z/my-project/scripts/firebase_api_key.txt').read().strip()


def call(name, method, url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {'Content-Type': 'application/json'} if body is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            code, raw = r.status, r.read()
    except urllib.error.HTTPError as e:
        code, raw = e.code, e.read()
    except Exception as e:
        print(f'[{name}] transport error: {e}')
        return
    print(f'[{name}] HTTP {code}')
    try:
        print(json.dumps(json.loads(raw.decode(errors='replace')), indent=2)[:1600])
    except Exception:
        print(raw.decode(errors='replace')[:600])
    print('-' * 60)


# 0. Which project does this key belong to? (SERVICE_DISABLED leaks project number)
call('project via NLP probe', 'POST',
     'https://language.googleapis.com/v1/documents:analyzeSentiment?key=' + KEY,
     {'document': {'content': 'hello', 'type': 'PLAIN_TEXT'}})

# 1. Legacy project config (used by older Firebase SDKs) - reveals projectId,
#    authorized domains and enabled sign-in methods if the key is accepted.
call('identitytoolkit v3 getProjectConfig', 'GET',
     'https://www.googleapis.com/identitytoolkit/v3/relyingparty/getProjectConfig?key=' + KEY)

# 2. Modern equivalent attempt
call('identitytoolkit v1 projects config (key)', 'GET',
     'https://identitytoolkit.googleapis.com/v1/projects?key=' + KEY)

# 3. Email/password provider state: disabled -> PASSWORD_LOGIN_DISABLED,
#    enabled -> INVALID_LOGIN_CREDENTIALS / EMAIL_NOT_FOUND (dummy creds, no user created)
call('password provider probe', 'POST',
     'https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=' + KEY,
     {'email': 'probe-not-a-real-user@playbeat.digital', 'password': 'x' * 16, 'returnSecureToken': False})

# 4. Anonymous provider state: empty signUp -> OPERATION_NOT_ALLOWED if disabled
call('anonymous provider probe', 'POST',
     'https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=' + KEY,
     {})

# 5. Phone provider state: sendVerificationCode
call('phone provider probe', 'POST',
     'https://identitytoolkit.googleapis.com/v1/accounts:sendVerificationCode?key=' + KEY,
     {'phoneNumber': '+15550000000', 'recaptchaToken': 'probe'})
