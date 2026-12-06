#!/usr/bin/env python3
"""Screenshot the live /live-tv page (viewport + full page) for visual QA."""
from playwright.sync_api import sync_playwright

URL = 'https://playbeat.digital/live-tv'
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=user-gesture-required'])
    pg = b.new_page(viewport={'width': 1440, 'height': 900})
    pg.goto(URL, wait_until='networkidle', timeout=45000)
    pg.wait_for_timeout(3500)
    pg.screenshot(path='/home/z/my-project/scripts/shot-livetv-top.png')
    pg.evaluate('window.scrollTo(0, 900)')
    pg.wait_for_timeout(1200)
    pg.screenshot(path='/home/z/my-project/scripts/shot-livetv-grid.png')
    errs = pg.evaluate("document.getElementById('err') ? document.getElementById('err').textContent : ''")
    title = pg.evaluate("document.getElementById('pTitle') ? document.getElementById('pTitle').textContent : ''")
    cards = pg.evaluate("document.querySelectorAll('.card').length")
    print('player title:', title)
    print('cards rendered:', cards)
    print('error box:', repr(errs[:120]))
    # also capture the storefront section (iframe embed) on the homepage
    pg2 = b.new_page(viewport={'width': 1440, 'height': 900})
    pg2.goto('https://playbeat.digital/', wait_until='domcontentloaded', timeout=45000)
    pg2.wait_for_timeout(5000)
    iframe_ok = pg2.evaluate("""() => { const f=document.querySelector('iframe'); return f ? f.src : 'NO-IFRAME'; }""")
    print('storefront iframe src:', iframe_ok)
    b.close()
print('done')
