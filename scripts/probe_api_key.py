#!/usr/bin/env python3
"""Probe the user-supplied Google API key.

Never prints the key itself - only status codes and response bodies.
Goal: 1) is the key valid? 2) which project does it belong to?
3) which APIs can it reach? 4) is the AdSense API enabled on that project?
"""
import json
import urllib.request
import urllib.parse
import urllib.error

KEY = open('/home/z/my-project/scripts/google_api_key.txt').read().strip()
PROJECT_ID = 'gen-lang-client-0751379865'
PROJECT_NUM = '18573703566'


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
    text = raw.decode(errors='replace')
    print(f'[{name}] HTTP {code}')
    try:
        print(json.dumps(json.loads(text), indent=2)[:1500])
    except Exception:
        print(text[:600])
    print('-' * 60)


# 1. Key validity + which project it belongs to.
#    "API not enabled" errors from a key-auth API leak the key's project number.
call('key-validity / Cloud NLP', 'POST',
     'https://language.googleapis.com/v1/documents:analyzeSentiment?key=' + KEY,
     {'document': {'content': 'hello', 'type': 'PLAIN_TEXT'}})

# 2. AdSense Management API with the key (expect OAuth-only / enablement error).
call('adsense v2 accounts (key auth)', 'GET',
     'https://adsense.googleapis.com/v2/accounts?pageSize=50&key=' + KEY)

# 3. Service Usage: is AdSense enabled on the SA project, using key auth.
call('serviceusage get adsense state (key auth)', 'GET',
     f'https://serviceusage.googleapis.com/v1/projects/{PROJECT_ID}/services/adsense.googleapis.com?key=' + KEY)

# 4. Try enabling AdSense with the key (expected 403 - keys cannot manage services).
call('serviceusage enable adsense (key auth)', 'POST',
     f'https://serviceusage.googleapis.com/v1/projects/{PROJECT_ID}/services/adsense.googleapis.com:enable?key=' + KEY)
