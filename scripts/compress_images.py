#!/usr/bin/env python3
"""Compress generated service visuals: PNG raws -> JPEG (960x540 cards, hero 1280 wide)."""
import os
from PIL import Image

RAW = '/home/z/my-project/creed-repo/public/img/services/raw'
OUT = '/home/z/my-project/creed-repo/public/img/services'
os.makedirs(OUT, exist_ok=True)

total_in = total_out = 0
for name in sorted(os.listdir(RAW)):
    if not name.endswith('.png'):
        continue
    key = name[:-4]
    src = os.path.join(RAW, name)
    dst = os.path.join(OUT, f'{key}.jpg')
    im = Image.open(src).convert('RGB')
    if key == 'hero-banner':
        target_w = 1280
    else:
        target_w = 960
    if im.width > target_w:
        ratio = target_w / im.width
        im = im.resize((target_w, round(im.height * ratio)), Image.LANCZOS)
    im.save(dst, 'JPEG', quality=80, optimize=True, progressive=True)
    si, so = os.path.getsize(src), os.path.getsize(dst)
    total_in += si
    total_out += so
    print(f'{key}: {si//1024}KB -> {so//1024}KB ({im.width}x{im.height})')

print(f'TOTAL: {total_in//1024//1024}MB -> {total_out//1024//1024}MB ({len(os.listdir(OUT))-1} files)')
