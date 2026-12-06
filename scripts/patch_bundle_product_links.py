#!/usr/bin/env python3
"""Patch the storefront SPA bundle: make /product/<sku> deep links work and
sync the URL when a product detail opens.

Fixes (playbeat.digital, bundle pbwork/dist/assets/index-CB80RdSZ.js):
  P1  deep-link effect race — fe (SKU from URL) was cleared by the
      `i.length>150` give-up branch (fires once the big digital list lands)
      before the services list had matched a service SKU; TV-plan SKUs were
      never handled. New logic: digital -> open parent modal (unchanged);
      service -> dispatch pb-inspect-service now + retry at +700ms (robust
      against listener registration order), clear fe; TV plan -> switch to the
      live-tv view (ke('live-tv')); unknown SKU -> clear only once the
      services list exists (o.length>0). Deps [i,o,fe] -> [i,o,u,fe].
  P2  digital card click (onInspectProduct:Ce) also history.replaceState to
      /product/<sku> so every opened product has a shareable URL.
  P3  service card click (2 sites, onClick:()=>f(e)) also replaceState to
      /product/<sku>.
  P4  service inspect-event listener (f(r)) also replaceState to /product/<sku>.

Backs up the original bundle next to it before patching. Validates with
node --check. Prints only md5s and anchor stats — no secrets involved.
"""
import hashlib
import shutil
import subprocess

PATH = '/home/z/my-project/pbwork/dist/assets/index-CB80RdSZ.js'

BT = '`'
data = open(PATH, encoding='utf-8').read()
orig_md5 = hashlib.md5(data.encode()).hexdigest()
shutil.copyfile(PATH, PATH + '.pre-product-links-20261201.bak')

edits = []


def edit(name, old, new, expect=1):
    c = data.count(old)
    if c != expect:
        raise SystemExit(f'ANCHOR MISMATCH [{name}]: found {c}, expected {expect} — aborting')
    edits.append((name, old, new))


# --- P1: robust deep-link effect (race fix + TV handling) ---
old_effect = (
    'let t=o.find(e=>e.sku===fe||e.id===fe);'
    't?(window.dispatchEvent(new CustomEvent(`pb-inspect-service`,{detail:t.sku})),pe(null))'
    ':i.length>150&&pe(null)},[i,o,fe])'
)
new_effect = (
    'let t=o.find(e=>e.sku===fe||e.id===fe);'
    'if(t){window.dispatchEvent(new CustomEvent(`pb-inspect-service`,{detail:t.sku}));'
    'window.setTimeout((()=>window.dispatchEvent(new CustomEvent(`pb-inspect-service`,{detail:t.sku}))),700);'
    'pe(null);return}'
    'let n=u.find(e=>e.sku===fe);'
    'if(n){ke(`live-tv`);pe(null);return}'
    'o.length>0&&pe(null)},[i,o,u,fe])'
)
edit('P1_deep_link_effect', old_effect, new_effect)

# --- P2: digital product click syncs the URL ---
edit('P2_digital_click_url', 'onInspectProduct:Ce',
     'onInspectProduct:e=>{Ce(e),history.replaceState(null,``,"/product/"+encodeURIComponent(e.sku))}')

# --- P3: service card clicks sync the URL (2 sites) ---
edit('P3_service_card_url', 'onClick:()=>f(e)',
     'onClick:()=>{f(e),history.replaceState(null,``,"/product/"+encodeURIComponent(e.sku))}', expect=2)

# --- P4: service inspect listener syncs the URL ---
old_listener = (
    'r&&(f(r),window.requestAnimationFrame(()=>{document.getElementById(`section2-services`)'
    '?.scrollIntoView({behavior:`smooth`,block:`start`})}))'
)
new_listener = (
    'r&&(f(r),history.replaceState(null,``,"/product/"+encodeURIComponent(r.sku)),'
    'window.requestAnimationFrame(()=>{document.getElementById(`section2-services`)'
    '?.scrollIntoView({behavior:`smooth`,block:`start`})}))'
)
edit('P4_listener_url', old_listener, new_listener)

for name, old, new in edits:
    data = data.replace(old, new)
    print(f'applied: {name}')

open(PATH, 'w', encoding='utf-8').write(data)
new_md5 = hashlib.md5(data.encode()).hexdigest()
print(f'bundle: {orig_md5} -> {new_md5}  ({len(data)} chars)')

r = subprocess.run(['node', '--check', PATH], capture_output=True, text=True)
print('node --check:', 'OK' if r.returncode == 0 else r.stderr[:800])
raise SystemExit(r.returncode)
