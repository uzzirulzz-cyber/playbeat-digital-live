#!/usr/bin/env python3
"""Patch local deployable artifacts for the new AdSense publisher (2026-12-06).

Owner publisher:  ca-pub-8299018145418498  (ads.txt line supplied by owner)
Old hard-coded:   ca-pub-9777611286139666 (worker template default)

Files patched (each with a .bak-pub-20261206 backup):
  1. pbwork/dist/index.html              3x: ownership <meta>, pagead2 client, comment
  2. pbwork/dist/assets/index-CB80RdSZ.js 1x: stale admin-card UI sentence
  3. pbwork/worker.final.js              1x: ADSENSE_DEFAULT_PUBLISHER fallback
Left untouched: the `ca-pub-1234567890123456` admin input placeholder (cosmetic),
and live-snapshot copies (live-index.html, live-assets/, worker-live-edge*.js).
"""
import shutil
from pathlib import Path

BASE = Path('/home/z/my-project/pbwork')
OLD = 'ca-pub-9777611286139666'
NEW = 'ca-pub-8299018145418498'
BAK_SUFFIX = '.bak-pub-20261206'

TARGETS = [
    BASE / 'dist/index.html',
    BASE / 'dist/assets/index-CB80RdSZ.js',
    BASE / 'worker.final.js',
]

for t in TARGETS:
    if not t.exists():
        print(f'SKIP (missing): {t}')
        continue
    s = t.read_text(encoding='utf-8')
    n = s.count(OLD)
    if n == 0:
        print(f'OK (no change needed): {t.name} — 0 occurrences')
        continue
    bak = t.with_name(t.name + BAK_SUFFIX)
    if not bak.exists():
        shutil.copy2(t, bak)
    t.write_text(s.replace(OLD, NEW), encoding='utf-8')
    print(f'PATCHED {t.name}: {n} x {OLD} -> {NEW} (backup: {bak.name})')

# verification pass
print('\nverification:')
for t in TARGETS:
    s = t.read_text(encoding='utf-8')
    print(f'  {t.name}: old={s.count(OLD)} new={s.count(NEW)}')
