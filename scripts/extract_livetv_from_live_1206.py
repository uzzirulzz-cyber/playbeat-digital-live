#!/usr/bin/env python3
"""Extract the embedded live-TV channel array(s) from the playbeat.live SPA bundle.

The .live homepage inlines its JS; channel lists are built via JSON.parse('<json>').
Safely extracts single-quoted JS string payloads (handling \\' escapes), parses the
JSON, and saves a merged, de-duplicated channel list.
"""
import json
import re

SRC = '/tmp/live_home.html'
OUT = '/home/z/my-project/scripts/livetv_from_live_1206.json'

h = open(SRC, encoding='utf-8', errors='ignore').read()

payloads = []
for m in re.finditer(r"JSON\.parse\('", h):
    i = m.end()
    buf = []
    while i < len(h):
        c = h[i]
        if c == '\\':
            # escaped char: keep backslash + next char (JS string escape)
            buf.append(h[i:i + 2])
            i += 2
            continue
        if c == "'":
            break
        buf.append(c)
        i += 1
    raw = ''.join(buf)
    # JS string escapes \' and \\ are not valid JSON escapes — unescape them
    raw = raw.replace("\\'", "'")
    if '.m3u8' in raw or '"stream"' in raw:
        payloads.append(raw)

print(f'candidate JSON.parse payloads with m3u8/stream: {len(payloads)}')
channels = []
seen_ids = set()
for raw in payloads:
    try:
        data = json.loads(raw)
    except Exception as e:
        print('  parse fail:', str(e)[:80], '| head:', raw[:80])
        continue
    if isinstance(data, dict):
        data = data.get('channels') or []
    if not isinstance(data, list):
        continue
    for ch in data:
        if not isinstance(ch, dict) or not ch.get('stream'):
            continue
        cid = str(ch.get('id') or ch.get('name'))
        if cid in seen_ids:
            continue
        seen_ids.add(cid)
        channels.append(ch)

print(f'total unique channels extracted: {len(channels)}')
cats = {}
for ch in channels:
    cats[str(ch.get('category'))] = cats.get(str(ch.get('category')), 0) + 1
print('categories:', json.dumps(cats, ensure_ascii=False))
keys = set()
for ch in channels[:50]:
    keys |= set(ch.keys())
print('union of keys:', sorted(keys))
json.dump(channels, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('saved:', OUT)
for ch in channels[:5]:
    print(' -', ch.get('number'), ch.get('name'), '|', ch.get('category'), '|', ch.get('stream')[:60])
