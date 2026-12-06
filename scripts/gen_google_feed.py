#!/usr/bin/env python3
"""Generate Google Merchant Center product feeds (RSS 2.0 + g: namespace)
from the Playbeat Digital KV catalog.

Outputs:
  public/data/google-shopping-feed-usd.xml  (target: any USD country)
  public/data/google-shopping-feed-pkr.xml  (target: Pakistan, PKR pricing)
Copies both to /home/z/my-project/download/ for reference.

Run: python3 scripts/gen_google_feed.py
"""
import html
import json
import os
import re
import sys

KV_CATALOG = '/tmp/kv-catalog.json'
REPO = '/home/z/my-project/pbwork/dist'
DOWNLOAD = '/home/z/my-project/download'
SITE = 'https://playbeat.digital'

def clean_text(s, limit):
    s = html.unescape(str(s or ''))
    s = re.sub(r'<[^>]+>', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s[:limit]

def buyer_products(state):
    out = []
    for p in state.get('digitalProducts', []):
        if p.get('published') is False or p.get('supplierVerified') is not True:
            continue
        code = p.get('publicCode') or ('PB-DIG-' + re.sub(r'[^a-zA-Z0-9]', '', p.get('sku', ''))[-8:])
        out.append({
            'sku': code,
            'name': clean_text(p.get('name'), 150),
            'platform': clean_text(p.get('platform'), 40),
            'category': clean_text(p.get('category'), 60),
            'description': clean_text(p.get('description'), 5000),
            'imageUrl': str(p.get('imageUrl') or ''),
            'priceUsd': round(float(p.get('priceUsd') or 0), 2),
            'pricePkr': int(float(p.get('pricePkr') or 0)),
            'stockCount': int(p.get('stockCount') or 0),
        })
    return out

def service_item_xml(svc, currency, price_value):
    link = f"{SITE}/product/{svc['sku']}?utm_source=google-shopping&utm_medium=cpc"
    title = svc['name'][:150]
    desc = clean_text(svc.get('shortDescription'), 5000)
    return f"""    <item>
      <g:id>{html.escape(svc['sku'])}</g:id>
      <title>{html.escape(title)}</title>
      <description>{html.escape(desc)}</description>
      <g:link>{html.escape(link)}</g:link>
      <g:image_link>{html.escape(SITE + svc['imageUrl'])}</g:image_link>
      <g:availability>in stock</g:availability>
      <g:price>{price_value} {currency}</g:price>
      <g:condition>new</g:condition>
      <g:identifier_exists>no</g:identifier_exists>
      <g:product_type>{html.escape(svc.get('category', 'Business Services'))}</g:product_type>
      <g:custom_label_0>Playbeat Business Service</g:custom_label_0>
      <g:custom_label_1>{html.escape(svc.get('packageLevel', ''))}</g:custom_label_1>
    </item>"""


def service_items(state, currency):
    out = []
    for svc in state.get('businessServices', []):
        if svc.get('published') is False:
            continue
        price_value = svc.get('optionalUsd') if currency == 'USD' else svc.get('recommendedPkr')
        out.append(service_item_xml(svc, currency, price_value))
    return out


def item_xml(p, currency, price_value):
    link = f"{SITE}/product/{p['sku']}?utm_source=google-shopping&utm_medium=cpc"
    avail = 'in stock' if p['stockCount'] > 0 else 'out of stock'
    title = f"{p['name']} ({p['platform']})" if p['platform'] and p['platform'].lower() not in p['name'].lower() else p['name']
    return f"""    <item>
      <g:id>{html.escape(p['sku'])}</g:id>
      <title>{html.escape(title[:150])}</title>
      <description>{html.escape(p['description'])}</description>
      <g:link>{html.escape(link)}</g:link>
      <g:image_link>{html.escape(p['imageUrl'])}</g:image_link>
      <g:availability>{avail}</g:availability>
      <g:price>{price_value} {currency}</g:price>
      <g:condition>new</g:condition>
      <g:identifier_exists>no</g:identifier_exists>
      <g:product_type>{html.escape(p['category'])}</g:product_type>
      <g:custom_label_0>{html.escape(p['platform'])}</g:custom_label_0>
      <g:custom_label_1>Instant Digital Delivery</g:custom_label_1>
    </item>"""

def build_feed(products, currency, price_key, state=None, services=True):
    header = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0">
  <channel>
    <title>Playbeat Digital — Genuine Digital Keys &amp; Game Store</title>
    <link>{SITE}</link>
    <description>Instant delivery digital keys: PC games, console games, gift cards, software and security products. Playbeat Digital — playbeat.digital</description>
"""
    items = []
    for p in products:
        price_value = p['priceUsd'] if price_key == 'priceUsd' else p['pricePkr']
        items.append(item_xml(p, currency, price_value))
    if services and state:
        items.extend(service_items(state, currency))
    footer = """  </channel>
</rss>
"""
    return header + '\n'.join(items) + '\n' + footer

def main():
    state = json.load(open(KV_CATALOG))
    products = buyer_products(state)
    print(f"buyer products: {len(products)}")

    os.makedirs(f'{REPO}/data', exist_ok=True)
    os.makedirs(DOWNLOAD, exist_ok=True)

    outputs = [
        (f'{REPO}/data/google-shopping-feed-usd.xml', 'USD', 'priceUsd'),
        (f'{REPO}/data/google-shopping-feed-pkr.xml', 'PKR', 'pricePkr'),
    ]
    for path, currency, price_key in outputs:
        # services excluded: their /img/* images 403 and /product/<svc-sku>
        # has no landing page — feed hygiene beats item count
        xml = build_feed(products, currency, price_key, state=None, services=False)
        open(path, 'w', encoding='utf-8').write(xml)
        size = os.path.getsize(path)
        print(f"written: {path} ({size/1024/1024:.2f} MB, {len(products)} items, {currency})")
        base = os.path.basename(path)
        open(f'{DOWNLOAD}/{base}', 'w', encoding='utf-8').write(xml)

    # Validate XML parses
    import xml.etree.ElementTree as ET
    for path, _, _ in outputs:
        tree = ET.parse(path)
        items = tree.getroot().findall('.//item')
        ns = {'g': 'http://base.google.com/ns/1.0'}
        ids = [i.find('g:id', ns).text for i in items]
        expected_count = len(products)
        assert len(ids) == expected_count, f"item count mismatch in {path}"
        assert len(set(ids)) == len(ids), "duplicate g:id entries"
        print(f"XML valid: {os.path.basename(path)} — {len(items)} items, unique ids OK")

if __name__ == '__main__':
    main()
