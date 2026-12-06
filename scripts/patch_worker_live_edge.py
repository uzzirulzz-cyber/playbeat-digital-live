#!/usr/bin/env python3
"""Add /privacy and /terms legal pages to the playbeat-live-edge worker.

The worker proxies everything to env.ORIGIN (service "playbeat-live") and
injects AdSense. We intercept /privacy and /terms BEFORE proxying and serve
standalone, crawlable HTML (AdSense requires a privacy policy on every site).
Deployment preserves the ORIGIN service binding and compatibility_date.
"""
import json
import subprocess

BASE = '/home/z/my-project/pbwork'
SRC_IN = f'{BASE}/worker-live-edge.js'
SRC_OUT = f'{BASE}/worker-live-edge-patched.js'
PRIV = f'{BASE}/privacy-live.html'
TERM = f'{BASE}/terms-live.html'
ACC = '334b708ffc14a0b4d48ebfa47634b423'
CT_FILE = '/home/z/my-project/scripts/cf_token.txt'

src = open(SRC_IN, 'r', encoding='utf-8').read()
priv = json.dumps(open(PRIV, 'r', encoding='utf-8').read())
term = json.dumps(open(TERM, 'r', encoding='utf-8').read())

fn_anchor = '''var edge_worker_default = {
  async fetch(request, env) {
    const response = await env.ORIGIN.fetch(request);'''
fn_new = f'''var PRIVACY_HTML = {priv};
var TERMS_HTML = {term};
function legalPageResponse(html) {{
  return new Response(html, {{
    headers: {{ "Content-Type": "text/html; charset=utf-8", "Cache-Control": "public, max-age=300" }}
  }});
}}
var edge_worker_default = {{
  async fetch(request, env) {{
    const url = new URL(request.url);
    const path = url.pathname.replace(/\\/+$/, "") || "/";
    if (path === "/privacy") return legalPageResponse(PRIVACY_HTML);
    if (path === "/terms") return legalPageResponse(TERMS_HTML);
    const response = await env.ORIGIN.fetch(request);'''

c1 = src.count(fn_anchor)
print('worker body anchor:', c1)
if c1 != 1:
    raise SystemExit('anchor mismatch - aborting')
patched = src.replace(fn_anchor, fn_new)
open(SRC_OUT, 'w', encoding='utf-8').write(patched)
print('wrote', SRC_OUT, len(patched), 'bytes')

r = subprocess.run(['node', '--check', SRC_OUT], capture_output=True, text=True)
print('node --check:', 'OK' if r.returncode == 0 else r.stderr[:800])
if r.returncode != 0:
    raise SystemExit(1)

metadata = json.dumps({
    "main_module": "edge-worker.js",
    "compatibility_date": "2026-10-16",
    "bindings": [
        {"type": "service", "name": "ORIGIN", "service": "playbeat-live"}
    ]
})

token = open(CT_FILE).read().strip()
curl_cmd = [
    'curl', '-s', '-X', 'PUT',
    f'https://api.cloudflare.com/client/v4/accounts/{ACC}/workers/services/playbeat-live-edge/environments/production/content',
    '-H', f'Authorization: Bearer {token}',
    '-F', f'metadata={metadata};type=application/json',
    '-F', f'edge-worker.js=@{SRC_OUT};filename=edge-worker.js;type=application/javascript+module',
]
r2 = subprocess.run(curl_cmd, capture_output=True, text=True)
print('deploy:', r2.stdout[:400])
