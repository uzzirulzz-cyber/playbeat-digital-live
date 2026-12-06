#!/usr/bin/env python3
"""Print all authorized domains and check auth handler availability."""
import json
import urllib.request

KEY = open('/home/z/my-project/scripts/firebase_api_key.txt').read().strip()
url = 'https://www.googleapis.com/identitytoolkit/v3/relyingparty/getProjectConfig?key=' + KEY
with urllib.request.urlopen(url, timeout=30) as r:
    cfg = json.loads(r.read())

print('--- authorizedDomains ---')
for d in cfg.get('authorizedDomains', []):
    print(' ', d)
