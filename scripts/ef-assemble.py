#!/usr/bin/env python3
"""Assemble crawled ElectronicFirst pages into the GameVault Product catalog."""
import json, glob, re, hashlib
from collections import OrderedDict

PAGES_DIR = '/home/z/my-project/data/ef-pages'
OUT_FULL = '/home/z/my-project/data/ef-products-full.json'
OUT_APP = '/home/z/my-project/src/data/ef-products.json'
OUT_DL = '/home/z/my-project/download/ef-products-catalog.json'
PKR = 278.5

# source category -> (category, platform hint)
CAT_MAP = {
    'best-sellers': ('Best Sellers', None),
    'trending-deals': ('Top Deals', None),
    'november-deals': ('Top Deals', None),
    'pc-games': ('PC Games', None),
    'cdkeys': ('PC Games', None),
    'xbox': ('Xbox', 'Xbox'),
    'xbox-game-pass': ('Console Subscriptions', 'Xbox'),
    'xbox-live-gold-memberships': ('Console Subscriptions', 'Xbox'),
    'xbox-one-console-games': ('Xbox', 'Xbox'),
    'xbox-gift-cards-us': ('Gift Cards', 'Xbox'),
    'xbox-gift-cards-uk': ('Gift Cards', 'Xbox'),
    'xbox-gift-cards-eu': ('Gift Cards', 'Xbox'),
    'xbox-gift-cards-international': ('Gift Cards', 'Xbox'),
    'playstation': ('PlayStation', 'PlayStation'),
    'playstation-plus-uk': ('Console Subscriptions', 'PlayStation'),
    'playstation-plus-us': ('Console Subscriptions', 'PlayStation'),
    'psn-cards-uk': ('Gift Cards', 'PlayStation'),
    'psn-cards-us': ('Gift Cards', 'PlayStation'),
    'psn-cards-eu': ('Gift Cards', 'PlayStation'),
    'psn-cards-international': ('Gift Cards', 'PlayStation'),
    'nintendo-switch-games': ('Nintendo', 'Nintendo'),
    'nintendo-switch-online-memberships': ('Console Subscriptions', 'Nintendo'),
    'nintendo-eshop-codes-eu-uk': ('Gift Cards', 'Nintendo'),
    'nintendo-eshop-codes-us': ('Gift Cards', 'Nintendo'),
    'steam-pc-games-preloaded': ('PC Games', 'Steam'),
    'pre-order': ('Pre-orders', None),
    'fortnite': ('Fortnite', None),
    'ef-gift-cards-usd': ('Gift Cards', None),
    'amazon-gift-cards-uk': ('Gift Cards', None),
    'amazon-gift-cards-us': ('Gift Cards', None),
    'steam-gift-cards-uk': ('Gift Cards', None),
    'steam-gift-cards-us': ('Gift Cards', None),
    'steam-gift-cards-eu': ('Gift Cards', None),
    'steam-gift-cards-international': ('Gift Cards', None),
    'itunes-gift-cards-uk': ('Gift Cards', None),
    'itunes-gift-cards-us': ('Gift Cards', None),
    'itunes-gift-cards-uae': ('Gift Cards', None),
    'google-play-gift-cards-uk': ('Gift Cards', None),
    'google-play-gift-cards-us': ('Gift Cards', None),
    'google-gift-cards-international': ('Gift Cards', None),
    'software': ('Software Keys', None),
    'anti-virus': ('Security & VPN', None),
    'windows-11-professional-retail-key': ('Software Keys', 'Windows / Office'),
    'windows-11-home-retail-key': ('Software Keys', 'Windows / Office'),
    'windows-10-home-retail-key': ('Software Keys', 'Windows / Office'),
    'microsoft-office-professional-plus-2021': ('Software Keys', 'Windows / Office'),
    'microsoft-office-professional-plus-2021-1-pc': ('Software Keys', 'Windows / Office'),
    'bundles_software-single-pc': ('Software Keys', None),
    'bundles_software': ('Software Keys', None),
    'bundles_software-windows-server': ('Software Keys', None),
    'bundles_software-visio': ('Software Keys', None),
    'bundles_software-project-pro': ('Software Keys', None),
    'fm27-deals': ('Top Deals', None),
    'mw4-deals': ('Top Deals', None),
}

def norm_platform(name, overlay_plat, cat):
    text = f'{overlay_plat or ""} {name}'.lower()
    if 'xbox' in text: return 'Xbox'
    if 'playstation' in text or ' psn' in text or 'ps5' in text or 'ps4' in text: return 'PlayStation'
    if 'nintendo' in text or 'switch' in text: return 'Nintendo'
    if 'steam' in text: return 'Steam'
    if 'windows' in text or 'office' in text or 'microsoft 365' in text: return 'Windows / Office'
    if 'vpn' in text or 'antivirus' in text or 'kaspersky' in text or 'bitdefender' in text or 'avast' in text or 'norton' in text: return 'Multi-Device'
    hint = CAT_MAP.get(cat, (None, None))[1]
    if hint: return hint
    if 'epic' in text: return 'PC'
    return 'PC'

def norm_category(name, plat, cat):
    text = name.lower()
    c = CAT_MAP.get(cat, ('PC Games', None))[0]
    if c == 'Best Sellers' or c == 'Top Deals' or c == 'Pre-orders':
        # infer from name
        if 'gift card' in text or 'gift code' in text or 'wallet' in text: return 'Gift Cards'
        if 'game pass' in text or 'ps plus' in text or 'playstation plus' in text or 'nintendo switch online' in text or 'membership' in text or 'subscription' in text or 'nitro' in text: return 'Console Subscriptions'
        if 'windows' in text or 'office' in text: return 'Software Keys'
        if 'vpn' in text or 'antivirus' in text or 'kaspersky' in text: return 'Security & VPN'
        return 'PC Games' if plat in ('PC', 'Steam') or plat is None else ('Xbox' if plat == 'Xbox' else 'PC Games')
    return c

def slug_sku(url):
    slug = url.rstrip('/').rsplit('/', 1)[-1][:60]
    h = hashlib.md5(url.encode()).hexdigest()[:6]
    base = re.sub(r'[^a-z0-9]+', '-', slug.lower()).strip('-').upper()[:42]
    return f'EF-{base}-{h}'.replace('--', '-')

def money(x):
    if x is None: return None
    return round(float(x), 2)

def main():
    products = {}
    files = sorted(glob.glob(f'{PAGES_DIR}/*.json'))
    page_count = 0
    for f in files:
        cat = f.split('/')[-1].split('__')[0].replace('.json', '')
        try:
            raw = json.load(open(f))
            s = json.loads(raw) if isinstance(raw, str) else raw
        except Exception:
            continue
        page_count += 1
        for p in s.get('products', []):
            url = (p.get('url') or '').split('?')[0].rstrip('/')
            if not url or 'electronicfirst.com' not in url: continue
            name = (p.get('name') or '').strip()
            if not name: continue
            sale = money(p.get('salePrice'))
            orig = money(p.get('originalPrice'))
            if sale is None: continue
            region = (p.get('region') or '').strip() or None
            oplat = (p.get('platform') or '').strip() or None
            stock = (p.get('stock') or '').strip()
            disc_txt = (p.get('discount') or '').strip()
            m = re.search(r'(\d+)', disc_txt)
            disc = int(m.group(1)) if m else (round(((orig - sale) / orig) * 100) if orig and orig > sale else 0)
            image = p.get('image') or None
            prev = products.get(url)
            # preference: entries with region info are richer (from category grids)
            if prev is not None:
                prev['cats'] = prev['cats'] | {cat}
                if region and not prev['region']:
                    prev['region'] = region
                    prev['oplat'] = oplat or prev['oplat']
                    if image and not prev['image']: prev['image'] = image
                continue
            products[url] = {
                'name': name, 'sale': sale, 'orig': orig, 'disc': disc,
                'region': region, 'oplat': oplat, 'stock': stock, 'image': image,
                'cats': {cat},
            }

    items = []
    for url, d in products.items():
        plat = norm_platform(d['name'], d['oplat'], list(d['cats'])[0])
        category = norm_category(d['name'], plat, sorted(d['cats'])[0])
        orig = d['orig'] if (d['orig'] and d['orig'] > d['sale']) else d['sale']
        stock = d['stock'] or 'In Stock'
        stock_l = stock.lower()
        if 'out of stock' in stock_l or stock_l == 'sold out':
            stock_count = 0
        elif 'preorder' in stock_l or 'pre-order' in stock_l or 'pre order' in stock_l:
            stock_count = 2
        else:
            stock_count = 30
        cats = sorted(d['cats'])
        region = d['region'] or 'Worldwide'
        desc = f"{d['name']} — {plat} digital product sold by Electronic First. Activation region: {region}. Current availability: {stock}."
        items.append({
            'sku': slug_sku(url),
            'publicCode': None,  # assigned after sorting
            'name': d['name'],
            'category': category,
            'platform': plat,
            'region': region,
            'originalPriceUsd': money(orig),
            'priceUsd': money(d['sale']),
            'pricePkr': round(d['sale'] * PKR),
            'discountPercent': int(d['disc']),
            'stockCount': stock_count,
            'stockStatus': 'In Stock' if stock_count == 30 else ('Preorder' if stock_count == 2 else 'Out of Stock'),
            'deliveryType': 'Instant Digital Key',
            'productUrl': url,
            'imageUrl': d['image'],
            'description': desc,
            'activationGuide': '',
            'sourceCategories': cats,
            'supplierVerified': True,
            'affiliatePartner': False,
            'published': True,
        })

    # sort: featured deals first, then discount desc, then price asc
    items.sort(key=lambda x: (-(x['discountPercent'] if x['discountPercent'] >= 40 else 0), -x['discountPercent'], x['priceUsd']))
    for i, it in enumerate(items):
        it['publicCode'] = f'PB-DIG-{i + 101}'
        it['featured'] = i < 8 or it['discountPercent'] >= 40

    # stats
    stats = {
        'totalRecords': sum(1 for f in files),
        'pages': page_count,
        'uniqueProducts': len(items),
        'byCategory': {},
        'byPlatform': {},
        'deals40plus': sum(1 for x in items if x['discountPercent'] >= 40),
        'inStock': sum(1 for x in items if x['stockStatus'] == 'In Stock'),
        'preorder': sum(1 for x in items if x['stockStatus'] == 'Preorder'),
    }
    for it in items:
        stats['byCategory'][it['category']] = stats['byCategory'].get(it['category'], 0) + 1
        stats['byPlatform'][it['platform']] = stats['byPlatform'].get(it['platform'], 0) + 1

    # slim version for the web app
    slim = [{k: it[k] for k in ('sku','publicCode','name','category','platform','region','originalPriceUsd','priceUsd','pricePkr','discountPercent','stockCount','stockStatus','deliveryType','productUrl','imageUrl','description','featured','published','supplierVerified','affiliatePartner')} for it in items]

    import os
    os.makedirs('/home/z/my-project/src/data', exist_ok=True)
    os.makedirs('/home/z/my-project/download', exist_ok=True)
    json.dump({'meta': stats, 'products': items}, open(OUT_FULL, 'w'), indent=1)
    json.dump({'meta': stats, 'products': slim}, open(OUT_APP, 'w'), indent=1)
    json.dump({'meta': stats, 'products': items}, open(OUT_DL, 'w'), indent=1)
    print(json.dumps(stats, indent=1))

if __name__ == '__main__':
    main()
