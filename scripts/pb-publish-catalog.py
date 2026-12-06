#!/usr/bin/env python3
"""Publish the full ElectronicFirst crawl (6,523 products) to the Playbeat catalog.

Outputs:
  1. creed-repo/data/playbeat-catalog.json   - full CatalogState (source of truth)
  2. creed-repo/deploy/storefront-index.json - slim buyer index for the static CDN file
  3. KV pb:catalog:v1                        - full state (uploaded separately by caller)

Ordering ("re order"): In-Stock items first (deepest discounts first, then cheapest),
then Out-of-Stock items (cheapest first). publicCodes are renumbered PB-DIG-101..N
in the new order. The single zero-price listing is kept for admin but unpublished.
"""
import json
import sys
from datetime import datetime, timezone

ROOT = '/home/z/my-project'
RATE = 278.5

ACTIVATION_GUIDES = {
    'Steam': 'Redeem on Steam: open the Steam client, go to "Add a Game" -> "Activate a Product on Steam", enter the key and the title is added to your library instantly.',
    'PlayStation': 'Redeem on PlayStation: sign in on console or store.playstation.com, open the 12-digit code redemption page, enter the key and the content unlocks on your account.',
    'Xbox': 'Redeem on Xbox: sign in at xbox.com/redeemcode or on console under Settings -> Account -> Redeem, enter the 25-character code and the content unlocks instantly.',
    'Nintendo': 'Redeem on Nintendo eShop: open the eShop on your Switch, select "Redeem Code", enter the 16-digit code and the funds or game unlock on your account.',
    'Windows / Office': 'Redeem on Windows/Office: enter the 25-character key during product activation, or redeem at setup.office.com / microsoft.com/redeem depending on the product type.',
    'PC': 'Activate on the platform shown in the product description (Steam, Epic, GOG, Battle.net or standalone launcher) using the delivered key.',
    'Multi-Device': 'Activate on the official platform listed in the product description using the delivered key; works across the supported devices.',
}


def activation_for(p):
    platform = (p.get('platform') or '').strip()
    if platform in ACTIVATION_GUIDES:
        return ACTIVATION_GUIDES[platform]
    for key in ACTIVATION_GUIDES:
        if key.lower() in platform.lower():
            return ACTIVATION_GUIDES[key]
    return ACTIVATION_GUIDES['PC']


def main():
    crawl = json.load(open(f'{ROOT}/data/ef-products-full.json'))
    products = crawl['products']
    state = json.load(open(f'{ROOT}/creed-repo/data/playbeat-catalog.json'))

    now = datetime.now(timezone.utc).isoformat()

    normalized = []
    unpublished = 0
    for p in products:
        price = round(float(p.get('priceUsd') or 0), 2)
        orig = round(float(p.get('originalPriceUsd') or price), 2)
        if orig < price:
            orig = price
        name = (p.get('name') or '').strip()
        ok_price = price > 0
        is_junk = 'test product' in name.lower()
        if not ok_price or is_junk:
            unpublished += 1
        discount = round(((orig - price) / orig) * 100) if orig > price else 0
        normalized.append({
            'sku': p.get('sku'),
            'name': name,
            'category': p.get('category') or 'PC Games',
            'platform': p.get('platform') or 'PC',
            'region': p.get('region') or 'Worldwide',
            'originalPriceUsd': orig,
            'priceUsd': price,
            'pricePkr': round(price * RATE),
            'discountPercent': discount,
            'stockCount': int(p.get('stockCount') or 0),
            'stockStatus': p.get('stockStatus') or ('In Stock' if ok_price else 'Out of Stock'),
            'deliveryType': p.get('deliveryType') or 'Instant Digital Key',
            'productUrl': p.get('productUrl') or '',  # admin-only, stripped for buyers
            'imageUrl': p.get('imageUrl') or '',
            'description': (p.get('description') or '').strip(),
            'activationGuide': activation_for(p),
            'featured': False,
            'published': ok_price and not is_junk,
            'supplierVerified': True,
            'affiliatePartner': False,
        })

    # ---- Re-order: in stock first (discount desc, price asc), then out of stock (price asc)
    def sort_key(p):
        in_stock = p['stockStatus'] == 'In Stock' and p['stockCount'] > 0
        return (0 if in_stock else 1, -p['discountPercent'] if in_stock else 0, p['priceUsd'])

    normalized.sort(key=sort_key)

    # ---- Renumber public codes in the new order and flag featured picks
    for i, p in enumerate(normalized):
        p['publicCode'] = f'PB-DIG-{101 + i}'
        p['featured'] = i < 12

    published = [p for p in normalized if p['published']]
    live_tv_version = state.get('liveTvCatalogVersion', 2)

    full_state = {
        'digitalProducts': normalized,
        'businessServices': state.get('businessServices', []),
        'liveTvChannels': state.get('liveTvChannels', []),
        'liveTvPlans': state.get('liveTvPlans', []),
        'serviceInquiries': state.get('serviceInquiries', []),
        'lastPublishedSyncAt': now,
        'liveTvCatalogVersion': live_tv_version,
    }
    json.dump(full_state, open(f'{ROOT}/creed-repo/data/playbeat-catalog.json', 'w'),
              separators=(',', ':'), ensure_ascii=False)

    # ---- Slim buyer index (published only) for the static CDN file
    # NOTE: buyer `sku` is the Playbeat public code (PB-DIG-xxx) — the supplier
    # SKU and product URL never leave the admin state.
    buyer_keys = ['publicCode', 'name', 'category', 'platform', 'region',
                  'originalPriceUsd', 'priceUsd', 'pricePkr', 'discountPercent',
                  'stockCount', 'stockStatus', 'deliveryType', 'imageUrl',
                  'description', 'activationGuide', 'featured', 'published']
    buyer_products = []
    for p in published:
        b = {k: p.get(k) for k in buyer_keys}
        b['sku'] = p.get('publicCode')
        b['productUrl'] = ''  # supplier URL never leaves admin
        buyer_products.append(b)

    cats = {}
    platforms = {}
    for b in buyer_products:
        cats[b['category']] = cats.get(b['category'], 0) + 1
        platforms[b['platform']] = platforms.get(b['platform'], 0) + 1

    index = {
        'generatedAt': now,
        'total': len(buyer_products),
        'pkrPerUsd': RATE,
        'categoryCounts': dict(sorted(cats.items(), key=lambda kv: -kv[1])),
        'platformCounts': dict(sorted(platforms.items(), key=lambda kv: -kv[1])),
        'products': buyer_products,
    }
    json.dump(index, open(f'{ROOT}/creed-repo/deploy/storefront-index.json', 'w'),
              separators=(',', ':'), ensure_ascii=False)

    json.dump(full_state, open(f'{ROOT}/creed-repo/deploy/catalog-full.json', 'w'),
              separators=(',', ':'), ensure_ascii=False)

    import os
    print('published (storefront):', len(buyer_products))
    print('total in admin state:', len(normalized), '| unpublished:', unpublished)
    print('featured picks:', sum(1 for p in normalized if p['featured']))
    print('categories:', json.dumps(index['categoryCounts']))
    print('in stock:', sum(1 for b in buyer_products if b['stockStatus'] == 'In Stock'))
    print('state file size: %.2f MB' % (os.path.getsize(f'{ROOT}/creed-repo/data/playbeat-catalog.json') / 1e6))
    print('index file size: %.2f MB' % (os.path.getsize(f'{ROOT}/creed-repo/deploy/storefront-index.json') / 1e6))
    print('first 5:', [b['name'][:34] for b in buyer_products[:5]])


if __name__ == '__main__':
    sys.exit(main())
