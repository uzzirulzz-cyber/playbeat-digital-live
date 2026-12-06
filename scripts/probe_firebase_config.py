#!/usr/bin/env python3
"""Full getProjectConfig dump: extract sign-in methods and authorized domains."""
import json
import urllib.request

KEY = open('/home/z/my-project/scripts/firebase_api_key.txt').read().strip()

for url in [
    'https://www.googleapis.com/identitytoolkit/v3/relyingparty/getProjectConfig?key=' + KEY,
]:
    with urllib.request.urlopen(url, timeout=30) as r:
        cfg = json.loads(r.read())

print('projectId field:', cfg.get('projectId'))
print('signIn:', json.dumps(cfg.get('signIn'), indent=2))
print('authorizedDomains count:', len(cfg.get('authorizedDomains', [])))
print('playbeat.digital authorized:', 'playbeat.digital' in json.dumps(cfg))
print('support account:', cfg.get('supportAccountId', ''))
# remaining fields
rest = {k: v for k, v in cfg.items() if k not in ('authorizedDomains', 'signIn')}
print('other fields:', json.dumps(rest, indent=2)[:800])
