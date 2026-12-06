#!/usr/bin/env python3
"""Download the deployed playbeat-live-edge worker and extract worker JS
from the multipart body the services content API returns."""
import json
import re
import urllib.request

TOKEN = open('/home/z/my-project/scripts/cf_token.txt').read().strip()
NAME = 'playbeat-live-edge'
URL = (f'https://api.cloudflare.com/client/v4/accounts/334b708ffc14a0b4d48ebfa47634b423'
       f'/workers/services/{NAME}/environments/production/content')

req = urllib.request.Request(URL, headers={'Authorization': f'Bearer {TOKEN}'})
with urllib.request.urlopen(req, timeout=60) as r:
    raw = r.read()
    ctype = r.headers.get('Content-Type', '')
print('Content-Type:', ctype, 'bytes:', len(raw))

out = '/home/z/my-project/pbwork/deployed-playbeat-live-edge.js'
if 'multipart' in ctype:
    m = re.search(r'boundary=([^;\s]+)', ctype)
    boundary = m.group(1).encode()
    parts = raw.split(b'--' + boundary)
    best = None
    for p in parts:
        if b'edge-worker.js' in p or b'addEventListener' in p or b'fetch(' in p:
            # strip part headers
            idx = p.find(b'\r\n\r\n')
            body = p[idx + 4:] if idx >= 0 else p
            body = body.rstrip(b'\r\n')
            if len(body) > len(best or b''):
                best = body
    if best is None:
        raise SystemExit('no JS part found')
    open(out, 'wb').write(best)
    print('extracted JS bytes:', len(best))
else:
    open(out, 'wb').write(raw)
    print('saved raw bytes:', len(raw))
