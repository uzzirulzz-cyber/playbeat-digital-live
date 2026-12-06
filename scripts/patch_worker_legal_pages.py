#!/usr/bin/env python3
"""Add server-rendered legal pages to the playbeat-digital worker bundle.

New routes (served before the SPA fallback, no JS required, crawlable):
- GET /privacy -> full privacy policy (fixes Meta App Review rejection:
  "Your privacy policy page ... does not have sufficient content")
- GET /terms   -> terms of service

Also adds /privacy and /terms to wrangler.jsonc run_worker_first.
"""
import json
import subprocess

BASE = '/home/z/my-project/pbwork'
SRC = f'{BASE}/worker.final.js'
DST = f'{BASE}/worker.final.js'          # patch in place; worker.js stays pristine
PRIV = f'{BASE}/privacy.html'
TERM = f'{BASE}/terms.html'
WRANGLER = f'{BASE}/wrangler.jsonc'

data = open(SRC, 'r', encoding='utf-8').read()
priv = json.dumps(open(PRIV, 'r', encoding='utf-8').read())          # valid JS string literal
term = json.dumps(open(TERM, 'r', encoding='utf-8').read())

route_anchor = '''    if (!path.startsWith("/api/")) {
      return env.ASSETS.fetch(request);
    }'''
route_new = '''    if (path === "/privacy" && method === "GET") {
      return legalPageResponse(PRIVACY_HTML);
    }
    if (path === "/terms" && method === "GET") {
      return legalPageResponse(TERMS_HTML);
    }
''' + route_anchor

fn_anchor = 'var worker_src_default = {'
fns = f'''var PRIVACY_HTML = {priv};
var TERMS_HTML = {term};
function legalPageResponse(html) {{
  return new Response(html, {{
    headers: {{ "Content-Type": "text/html; charset=utf-8", "Cache-Control": "public, max-age=300" }}
  }});
}}
__name(legalPageResponse, "legalPageResponse");
''' + fn_anchor

c1 = data.count(route_anchor)
c2 = data.count(fn_anchor)
print('route anchor:', c1, '| fn anchor:', c2)
if c1 != 1 or c2 != 1:
    raise SystemExit('anchor mismatch - aborting')

data = data.replace(route_anchor, route_new)
data = data.replace(fn_anchor, fns)
open(DST, 'w', encoding='utf-8').write(data)
print('wrote', DST, len(data), 'bytes')

# --- wrangler.jsonc: run_worker_first must include /privacy and /terms ---
w = open(WRANGLER, 'r', encoding='utf-8').read()
old_rwf = '"run_worker_first": ["/api/*", "/oauth2/*", "/ads.txt"]'
new_rwf = '"run_worker_first": ["/api/*", "/oauth2/*", "/ads.txt", "/privacy", "/terms"]'
if new_rwf in w:
    print('wrangler run_worker_first: already updated')
elif old_rwf in w:
    w = w.replace(old_rwf, new_rwf)
    open(WRANGLER, 'w', encoding='utf-8').write(w)
    print('wrangler run_worker_first: updated')
else:
    raise SystemExit('run_worker_first anchor not found - aborting')

r = subprocess.run(['node', '--check', DST], capture_output=True, text=True)
print('node --check:', 'OK' if r.returncode == 0 else r.stderr[:800])
