#!/usr/bin/env python3
"""Compress Playbeat branding/TV/category images in place (keep filenames)."""
import os
from PIL import Image

TARGETS = [
    '/home/z/my-project/creed-repo/public/assets/playbeat/tv',
    '/home/z/my-project/creed-repo/public/assets/playbeat',
    '/home/z/my-project/creed-repo/src/assets/images',
]

total_before = total_after = 0
for d in TARGETS:
    for name in sorted(os.listdir(d)):
        p = os.path.join(d, name)
        if not os.path.isfile(p):
            continue
        if name.endswith('.jpg'):
            before = os.path.getsize(p)
            if before < 250_000:
                continue  # already small
            im = Image.open(p).convert('RGB')
            if im.width > 800:
                r = 800 / im.width
                im = im.resize((800, round(im.height * r)), Image.LANCZOS)
            im.save(p, 'JPEG', quality=75, optimize=True, progressive=True)
            after = os.path.getsize(p)
            total_before += before
            total_after += after
            print(f'{name}: {before//1024}KB -> {after//1024}KB')

print(f'TOTAL: {total_before//1024//1024}MB -> {total_after//1024//1024}MB')
