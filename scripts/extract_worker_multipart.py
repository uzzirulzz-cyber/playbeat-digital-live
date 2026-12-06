#!/usr/bin/env python3
"""Extract the real worker.js + sourcemap from the multipart download, then
re-apply the WhatsApp probe patches to the extracted worker code."""
import json, re, subprocess

RAW = '/home/z/my-project/pbwork/deployed-playbeat-digital.js'
raw = open(RAW, 'r', encoding='utf-8', errors='replace').read()
boundary = re.match(r'--([0-9a-f]{32,80})', raw).group(1)

parts = raw.split('--' + boundary)
worker_code = None
src_map = None
for p in parts:
    if 'name="worker.js"' in p:
        # strip headers: content begins after first blank line (\n\n)
        body = p.split('\n\n', 1)[1]
        if body.endswith('\n'):
            body = body[:-1]
        worker_code = body
    elif 'name="worker.js.map"' in p:
        body = p.split('\n\n', 1)[1]
        if body.endswith('\n'):
            body = body[:-1]
        try:
            src_map = json.loads(body)
        except Exception as e:
            print('map parse warn:', e)

assert worker_code, 'worker.js part not found'
print('worker.js extracted:', len(worker_code), 'chars')
open('/home/z/my-project/pbwork/worker.js', 'w', encoding='utf-8').write(worker_code)

if src_map:
    print('sourcemap sources:', src_map.get('sources'))
    for name, content in zip(src_map.get('sources', []), src_map.get('sourcesContent', []) or []):
        if name.endswith('.js'):
            fn = '/home/z/my-project/pbwork/current-' + name.replace('/', '_')
            open(fn, 'w', encoding='utf-8').write(content)
            print('wrote', fn, len(content), 'chars')

r = subprocess.run(['node', '--check', '/home/z/my-project/pbwork/worker.js'], capture_output=True, text=True)
print('node --check (pristine):', 'OK' if r.returncode == 0 else r.stderr[:400])
