#!/usr/bin/env python3
"""Switch the AdSense OAuth flow to the user's new web OAuth client
(project playbeat-507718) whose registered redirect URI is
https://playbeat.digital/oauth2callback.

- ADSENSE_REDIRECT_URI constant -> /oauth2callback
- new GET /oauth2callback route -> handleAdsenseOAuthCallback (old route kept)
- /oauth2callback added to wrangler run_worker_first
Secrets GOOGLE_ADSENSE_CLIENT_ID/SECRET are updated separately via wrangler.
"""
import subprocess

BASE = '/home/z/my-project/pbwork'
SRC = f'{BASE}/worker.final.js'
WRANGLER = f'{BASE}/wrangler.jsonc'

data = open(SRC, 'r', encoding='utf-8').read()

# 1. redirect URI constant
old_uri = 'var ADSENSE_REDIRECT_URI = "https://playbeat.digital/oauth2/adsense/callback";'
new_uri = 'var ADSENSE_REDIRECT_URI = "https://playbeat.digital/oauth2callback";'
c1 = data.count(old_uri)
print('redirect URI anchor:', c1)
if c1 != 1:
    raise SystemExit('URI anchor mismatch - aborting')
data = data.replace(old_uri, new_uri)

# 2. route: add /oauth2callback alias next to existing adsense callback route
route_anchor = '''if (path === "/oauth2/adsense/callback" && method === "GET") {
      return handleAdsenseOAuthCallback(url, env);
    }'''
route_new = '''if (path === "/oauth2/adsense/callback" && method === "GET") {
      return handleAdsenseOAuthCallback(url, env);
    }
    if (path === "/oauth2callback" && method === "GET") {
      return handleAdsenseOAuthCallback(url, env);
    }'''
c2 = data.count(route_anchor)
print('route anchor:', c2)
if c2 != 1:
    raise SystemExit('route anchor mismatch - aborting')
data = data.replace(route_anchor, route_new)

open(SRC, 'w', encoding='utf-8').write(data)
print('wrote', SRC, len(data), 'bytes')

# 3. wrangler.jsonc run_worker_first
w = open(WRANGLER, 'r', encoding='utf-8').read()
old_rwf = '"run_worker_first": ["/api/*", "/oauth2/*", "/ads.txt", "/privacy", "/terms"]'
new_rwf = '"run_worker_first": ["/api/*", "/oauth2/*", "/oauth2callback", "/ads.txt", "/privacy", "/terms"]'
if new_rwf in w:
    print('wrangler run_worker_first: already updated')
elif old_rwf in w:
    w = w.replace(old_rwf, new_rwf)
    open(WRANGLER, 'w', encoding='utf-8').write(w)
    print('wrangler run_worker_first: updated')
else:
    raise SystemExit('run_worker_first anchor not found - aborting')

r = subprocess.run(['node', '--check', SRC], capture_output=True, text=True)
print('node --check:', 'OK' if r.returncode == 0 else r.stderr[:800])
