#!/usr/bin/env python3
"""Decode the two embedded base64 logos from the uploaded sign-in page,
compare them, and re-encode to a compact WebP data URI for embedding."""
import base64, hashlib, io, re, sys
from PIL import Image

SRC = "/home/z/my-project/upload/Sign in · Playbeat Digital.html"
GIANT_LINES = [132, 143]  # 1-indexed lines containing the base64 imgs

payloads = []
with open(SRC, encoding="utf-8") as f:
    lines = f.read().splitlines()
for n in GIANT_LINES:
    line = lines[n - 1]
    m = re.search(r'base64,([A-Za-z0-9+/=]+)', line)
    assert m, f"no base64 in line {n}"
    payloads.append((n, base64.b64decode(m.group(1))))

for n, data in payloads:
    h = hashlib.md5(data).hexdigest()
    img = Image.open(io.BytesIO(data))
    print(f"line {n}: {len(data)} bytes  md5={h[:12]}  format={img.format}  size={img.size}  mode={img.mode}")

d1, d2 = payloads[0][1], payloads[1][1]
identical = hashlib.md5(d1).hexdigest() == hashlib.md5(d2).hexdigest()
print("pixel-identical:", identical)

if not identical:
    a = Image.open(io.BytesIO(d1)).convert("RGBA")
    b = Image.open(io.BytesIO(d2)).convert("RGBA")
    if a.size == b.size:
        diff = sum(1 for pa, pb in zip(a.getdata(), b.getdata()) if pa != pb)
        print(f"pixel diff count: {diff} / {a.size[0]*a.size[1]}")

# re-encode payload 1
img = Image.open(io.BytesIO(d1))
has_alpha = img.mode in ("RGBA", "LA", "PA") or (img.mode == "P" and "transparency" in img.info)
print("has alpha:", has_alpha, "orig size:", img.size)
target = 640
if max(img.size) > target:
    img = img.resize((target, target), Image.LANCZOS)
img = img.convert("RGBA")
buf = io.BytesIO()
img.save(buf, "WEBP", quality=85, method=6)
webp = buf.getvalue()
print(f"webp: {len(webp)} bytes  ({len(webp)/len(d1)*100:.1f}% of original)")
out = "data:image/webp;base64," + base64.b64encode(webp).decode()
with open("/tmp/login_logo.webp.b64", "w") as f:
    f.write(out)
print("data uri written:", len(out), "chars")
