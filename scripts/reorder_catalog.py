#!/usr/bin/env python3
"""Re-order the Playbeat catalog so the storefront leads with premium,
high-demand items (subscriptions, gift cards, platform categories) and the
PC-games long tail follows by discount. Renumbers publicCodes PB-DIG-101+
sequentially and regenerates all three derived JSON files."""

import json
import re
from collections import Counter
from pathlib import Path

REPO = Path('/home/z/my-project/creed-repo')
RATE = 278.5

CATALOG_PATH = REPO / 'data' / 'playbeat-catalog.json'
FULL_PATH = REPO / 'deploy' / 'catalog-full.json'
INDEX_PATH = REPO / 'public' / 'data' / 'storefront-index.json'
SEED_PATH = REPO / 'deploy' / 'catalog-seed.json'

PREMIUM_PATTERNS = [
    r'game pass',
    r'playstation plus',
    r'\bps plus\b',
    r'nintendo switch online',
    r'\bpsn\b',
    r'itunes',
    r'app store',
    r'netflix',
    r'spotify',
    r'razer gold',
    r'steam wallet',
    r'google play',
    r'apple gift',
    r'amazon gift',
    r'\bamazon\b',
    r'roblox',
    r'v-?bucks',
    r'xbox live',
    r'playstation store',
    r'nintendo e?shop',
    r'gift card',
    r'gift card\b',
]
PREMIUM_RE = re.compile('|'.join(PREMIUM_PATTERNS), re.IGNORECASE)

TIER2_CATEGORIES = {'Gift Cards', 'Xbox', 'PlayStation', 'Nintendo', 'Fortnite'}
TIER3_CATEGORIES = {'Software Keys', 'Security & VPN'}


def price_of(p):
    try:
        return float(p.get('priceUsd') or 0)
    except (TypeError, ValueError):
        return 0.0


def discount_of(p):
    try:
        return float(p.get('discountPercent') or 0)
    except (TypeError, ValueError):
        return 0.0


def tier_of(p):
    if p.get('published') is False:
        return 99
    if p.get('featured') is True:
        return 0
    cat = p.get('category') or ''
    name = p.get('name') or ''
    if cat == 'Console Subscriptions' or PREMIUM_RE.search(name):
        return 1
    if cat in TIER2_CATEGORIES:
        return 2
    if cat in TIER3_CATEGORIES:
        return 3
    if cat == 'PC Games':
        return 4
    return 3.5  # any future category lands ahead of the PC-games tail


def buyer_shape(p):
    """Mirror the worker's buyerProducts() mapping exactly."""
    return {
        'sku': p.get('publicCode') or f"PB-DIG-{p['sku'][-8:]}",
        'publicCode': p.get('publicCode'),
        'name': p['name'],
        'category': p['category'],
        'platform': p['platform'],
        'region': p['region'],
        'originalPriceUsd': p.get('originalPriceUsd'),
        'priceUsd': p['priceUsd'],
        'pricePkr': p['pricePkr'],
        'discountPercent': p.get('discountPercent'),
        'stockCount': p.get('stockCount'),
        'stockStatus': p.get('stockStatus'),
        'deliveryType': p.get('deliveryType'),
        'productUrl': '',
        'imageUrl': p.get('imageUrl'),
        'description': p.get('description'),
        'activationGuide': p.get('activationGuide'),
        'featured': p.get('featured'),
        'published': p.get('published'),
    }


def main():
    catalog = json.loads(CATALOG_PATH.read_text())
    products = catalog['digitalProducts']

    # sanity: si sku mapping reference
    try:
        si_cur = json.loads(INDEX_PATH.read_text())
        if si_cur.get('products'):
            cur0 = si_cur['products'][0]
            print(f"current SI sample: sku={cur0.get('sku')!r:.60} publicCode={cur0.get('publicCode')!r:.20}")
    except Exception as exc:  # noqa: BLE001
        print('index read note:', exc)

    tiers = Counter(tier_of(p) for p in products)
    print('tier distribution:', dict(sorted(tiers.items(), key=lambda kv: kv[0])))

    by_tier: dict[float, list] = {}
    for p in products:
        by_tier.setdefault(tier_of(p), []).append(p)

    ordered: list = []
    for tier in sorted(by_tier):
        group = by_tier[tier]
        if tier == 0:
            group.sort(key=lambda p: (price_of(p), p['name']))
        else:
            group.sort(key=lambda p: (-discount_of(p), price_of(p), p['name'].casefold()))
        ordered.extend(group)

    # sequential public codes PB-DIG-101.. in storefront order
    for i, p in enumerate(ordered):
        p['publicCode'] = f'PB-DIG-{101 + i}'
        if p.get('published') is False:
            p['featured'] = False

    catalog['digitalProducts'] = ordered

    published_verified = [p for p in ordered if p.get('published') is not False and p.get('supplierVerified') is True]
    print(f'ordered: {len(ordered)} total | published+verified storefront: {len(published_verified)}')
    print('new first 15:', [p['name'][:45] for p in ordered[:15]])
    print('first-15 prices:', [f"{p['priceUsd']}/{p['pricePkr']}" for p in ordered[:15]])

    # --- write full catalog copies ---
    for path in (CATALOG_PATH, FULL_PATH):
        path.write_text(json.dumps(catalog, ensure_ascii=False, separators=(',', ':')))
    print(f"wrote {CATALOG_PATH.name} + {FULL_PATH.name} ({CATALOG_PATH.stat().st_size} bytes)")

    # --- storefront index (static CDN hydration file) ---
    si = {
        'generatedAt': catalog.get('lastPublishedSyncAt'),
        'products': [buyer_shape(p) for p in published_verified],
    }
    INDEX_PATH.write_text(json.dumps(si, ensure_ascii=False, separators=(',', ':')))
    print(f"wrote {INDEX_PATH} ({INDEX_PATH.stat().st_size} bytes, {len(si['products'])} products)")

    # --- emergency seed: top 60 published products + all other sections ---
    seed = {
        'digitalProducts': ordered[:60],
        'businessServices': catalog.get('businessServices', []),
        'liveTvChannels': catalog.get('liveTvChannels', []),
        'liveTvPlans': catalog.get('liveTvPlans', []),
        'serviceInquiries': [],
        'lastPublishedSyncAt': catalog.get('lastPublishedSyncAt'),
        'liveTvCatalogVersion': catalog.get('liveTvCatalogVersion'),
    }
    SEED_PATH.write_text(json.dumps(seed, ensure_ascii=False, separators=(',', ':')))
    print(f"wrote {SEED_PATH} ({SEED_PATH.stat().st_size} bytes, top {len(seed['digitalProducts'])} products)")

    cat_counts = Counter(p['category'] for p in published_verified[:120])
    print('page-1 category mix:', dict(cat_counts.most_common()))


if __name__ == '__main__':
    main()
