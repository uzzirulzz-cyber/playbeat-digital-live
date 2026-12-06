#!/usr/bin/env python3
"""Health-check all 72 embedded HLS stream URLs (GET first bytes, 12s timeout)."""
import concurrent.futures
import json
import urllib.request

chs = json.load(open('/home/z/my-project/scripts/livetv_from_live_1206.json'))
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36'


def check(c):
    req = urllib.request.Request(c['stream'], headers={'User-Agent': UA})
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            head = r.read(256)
            ok = head.lstrip().startswith(b'#EXTM3U') or b'#EXT' in head
            return (r.status, ok, c['name'])
    except Exception as e:
        return (getattr(e, 'code', 0) or 0, False, c['name'])


with concurrent.futures.ThreadPoolExecutor(max_workers=24) as ex:
    results = list(ex.map(check, chs))

ok200 = [r for r in results if r[0] == 200 and r[1]]
non200 = [r for r in results if not (r[0] == 200 and r[1])]
print(f'healthy manifests: {len(ok200)}/{len(results)}')
bad = [(s, n) for s, ok, n in non200]
from collections import Counter
print('status histogram:', dict(Counter(str(s) for s, _, _ in non200)))
print('unhealthy channels:')
for s, n in bad:
    print(f'  [{s}] {n}')
