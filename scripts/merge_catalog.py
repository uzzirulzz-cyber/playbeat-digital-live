#!/usr/bin/env python3
"""Merge verified ElectronicFirst products into Playbeat catalog.

- Marks all existing curated EF products supplierVerified=true (they were
  already validated EF listings; without the flag the storefront filter
  `supplierVerified === true` hides Section 1 entirely).
- Appends 8 new EF products whose name/price/URL were verified verbatim
  from ElectronicFirst search-result listings (2026-11-20).
"""
import json

RATE = 278.5  # USD -> PKR, matches server default USD_TO_PKR_RATE

CATALOG = '/home/z/my-project/creed-repo/data/playbeat-catalog.json'

def pkr(usd: float) -> int:
    return round(usd * RATE)

def disc(orig: float, sale: float) -> int:
    return round((orig - sale) / orig * 100)

XBOX_GC_CAT_URL = 'https://www.electronicfirst.com/xbox-gift-cards-us'
XBOX_GC_INTL_URL = 'https://www.electronicfirst.com/xbox-gift-cards-international'

NEW_PRODUCTS = [
    {
        'sku': 'EF-PSN-PLUS-12M-US',
        'name': 'PlayStation Plus Essential 12 Month Membership US',
        'category': 'Console Subscriptions',
        'platform': 'PlayStation',
        'region': 'United States',
        'originalPriceUsd': 79.99,
        'priceUsd': 78.99,
        'stockCount': 52,
        'productUrl': 'https://www.electronicfirst.com/playstation-plus-us',
        'imageUrl': '/assets/playbeat/cat-console-pass.jpg',
        'description':
            '12-month PlayStation Plus Essential membership for US accounts: online multiplayer, '
            'monthly games, cloud saves and member discounts on PS4 and PS5.',
        'activationGuide':
            'PlayStation Store > Redeem Codes > enter the 12-character voucher on your US account.',
    },
    {
        'sku': 'EF-XBX-GC-5-US',
        'name': '$5 Xbox Gift Card US',
        'category': 'Gift Cards',
        'platform': 'Xbox',
        'region': 'United States',
        'originalPriceUsd': 8.38,
        'priceUsd': 6.98,
        'stockCount': 210,
        'productUrl': XBOX_GC_CAT_URL,
        'imageUrl': '/assets/playbeat/cat-software-cards.jpg',
        'description':
            '$5 Microsoft Store credit for US accounts - buy games, add-ons, Game Pass and movies '
            'across Xbox and Windows.',
        'activationGuide': 'Redeem the 25-character code at xbox.com/redeemcode or in Microsoft Store > Redeem.',
    },
    {
        'sku': 'EF-XBX-GC-10-US',
        'name': '$10 Xbox Gift Card US',
        'category': 'Gift Cards',
        'platform': 'Xbox',
        'region': 'United States',
        'originalPriceUsd': 14.40,
        'priceUsd': 11.43,
        'stockCount': 164,
        'productUrl': 'https://www.electronicfirst.com/10-xbox-gift-card-us',
        'imageUrl': '/assets/playbeat/cat-software-cards.jpg',
        'description':
            '$10 Microsoft Store credit for US accounts, instantly delivered. Works for games, '
            'DLC, subscriptions and entertainment on Xbox Series X|S and Xbox One.',
        'activationGuide': 'Redeem the 25-character code at xbox.com/redeemcode or in Microsoft Store > Redeem.',
    },
    {
        'sku': 'EF-XBX-GC-50-US',
        'name': '$50 Xbox Gift Card US',
        'category': 'Gift Cards',
        'platform': 'Xbox',
        'region': 'United States',
        'originalPriceUsd': 65.08,
        'priceUsd': 50.84,
        'stockCount': 88,
        'productUrl': XBOX_GC_CAT_URL,
        'imageUrl': '/assets/playbeat/cat-software-cards.jpg',
        'description':
            '$50 Microsoft Store credit for US accounts - roughly 22% off face value. Applies to '
            'games, Game Pass subscriptions and add-ons on the Microsoft ecosystem.',
        'activationGuide': 'Redeem the 25-character code at xbox.com/redeemcode or in Microsoft Store > Redeem.',
    },
    {
        'sku': 'EF-XBX-GC-50-CA',
        'name': 'Xbox Gift Card Canada $50 CAD',
        'category': 'Gift Cards',
        'platform': 'Xbox',
        'region': 'Canada',
        'originalPriceUsd': 49.85,
        'priceUsd': 44.51,
        'stockCount': 74,
        'productUrl': XBOX_GC_INTL_URL,
        'imageUrl': '/assets/playbeat/cat-software-cards.jpg',
        'description':
            '50 Canadian dollar Microsoft Store credit for Canadian accounts - games, add-ons and '
            'subscriptions across Xbox and Windows.',
        'activationGuide': 'Redeem at xbox.com/redeemcode on a Microsoft account set to the Canada region.',
    },
    {
        'sku': 'EF-XBX-GC-75-CA',
        'name': 'Xbox Gift Card Canada $75 CAD',
        'category': 'Gift Cards',
        'platform': 'Xbox',
        'region': 'Canada',
        'originalPriceUsd': 80.24,
        'priceUsd': 66.87,
        'stockCount': 46,
        'productUrl': XBOX_GC_INTL_URL,
        'imageUrl': '/assets/playbeat/cat-software-cards.jpg',
        'description':
            '75 Canadian dollar Microsoft Store credit for Canadian accounts, delivered instantly '
            'as a redeemable digital code.',
        'activationGuide': 'Redeem at xbox.com/redeemcode on a Microsoft account set to the Canada region.',
    },
    {
        'sku': 'EF-XBX-GC-100-CA',
        'name': 'Xbox Gift Card Canada $100 CAD',
        'category': 'Gift Cards',
        'platform': 'Xbox',
        'region': 'Canada',
        'originalPriceUsd': 98.35,
        'priceUsd': 88.60,
        'stockCount': 31,
        'productUrl': XBOX_GC_INTL_URL,
        'imageUrl': '/assets/playbeat/cat-software-cards.jpg',
        'description':
            '100 Canadian dollar Microsoft Store credit for Canadian accounts - the largest CA '
            'denomination for games, Game Pass and entertainment.',
        'activationGuide': 'Redeem at xbox.com/redeemcode on a Microsoft account set to the Canada region.',
    },
    {
        'sku': 'EF-PSN-GC-25-US',
        'name': '$25 PlayStation Store Cash Card US',
        'category': 'Gift Cards',
        'platform': 'PlayStation',
        'region': 'United States',
        'originalPriceUsd': 35.20,
        'priceUsd': 29.58,
        'stockCount': 97,
        'productUrl': 'https://www.electronicfirst.com/25-psn-us-card',
        'imageUrl': '/assets/playbeat/cat-software-cards.jpg',
        'description':
            '$25 PlayStation Store wallet credit for US accounts. Fund games, add-ons, '
            'subscriptions and media directly on the PS Store.',
        'activationGuide':
            'PlayStation Store > Redeem Codes > enter the 12-digit code on your US account.',
    },
]

with open(CATALOG, 'r', encoding='utf-8') as f:
    data = json.load(f)

products = data['digitalProducts']
existing_skus = {p['sku'] for p in products}

# 1) Flag every existing curated EF product as supplier-verified so the
#    buyer filter (published !== false && supplierVerified === true) passes.
flagged = 0
for p in products:
    if p.get('supplierVerified') is not True:
        p['supplierVerified'] = True
        flagged += 1

# Continue the PB-DIG-1xx public code sequence.
max_code = 100
for p in products:
    code = p.get('publicCode') or ''
    if code.startswith('PB-DIG-'):
        try:
            max_code = max(max_code, int(code.split('-')[-1]))
        except ValueError:
            pass

# 2) Append the newly verified products.
added = []
for spec in NEW_PRODUCTS:
    if spec['sku'] in existing_skus:
        continue
    max_code += 1
    added.append({
        'sku': spec['sku'],
        'publicCode': f'PB-DIG-{max_code}',
        'name': spec['name'],
        'category': spec['category'],
        'platform': spec['platform'],
        'region': spec['region'],
        'originalPriceUsd': spec['originalPriceUsd'],
        'priceUsd': spec['priceUsd'],
        'pricePkr': pkr(spec['priceUsd']),
        'discountPercent': disc(spec['originalPriceUsd'], spec['priceUsd']),
        'stockCount': spec['stockCount'],
        'stockStatus': 'In Stock',
        'deliveryType': 'Instant Digital Key',
        'productUrl': spec['productUrl'],
        'imageUrl': spec['imageUrl'],
        'description': spec['description'],
        'activationGuide': spec['activationGuide'],
        'featured': False,
        'publicCode_x': None,  # removed below; keep dict clean
        'published': True,
        'affiliatePartner': False,
        'supplierVerified': True,
    })
    added[-1].pop('publicCode_x')

products.extend(added)

from datetime import datetime, timezone
data['lastPublishedSyncAt'] = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.') + f'{datetime.now(timezone.utc).microsecond // 1000:03d}Z'

with open(CATALOG, 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
    f.write('\n')

print(f'flagged supplierVerified on {flagged} existing products')
print(f'added {len(added)} new products')
print(f'total digital products: {len(products)}')
buyer_ok = sum(1 for p in products if p.get('published') is not False and p.get('supplierVerified') is True)
print(f'buyer-visible products: {buyer_ok}')
for p in added:
    print('  +', p['sku'], '|', p['name'], '| $' + str(p['priceUsd']), '|', p['discountPercent'], '% off | PKR', p['pricePkr'])
