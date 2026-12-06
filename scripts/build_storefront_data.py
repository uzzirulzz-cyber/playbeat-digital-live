#!/usr/bin/env python3
"""Build the storefront data files served at playbeat.digital/data/:

  data/storefront-index.json          -> {"products": [...]} consumed by the SPA
                                         (replaces the 120-product embed with the
                                         full catalog so deep links /product/<code>
                                         resolve for every item)
  data/google-shopping-feed-usd.xml   -> Merchant Center primary feed (USD)
  data/google-shopping-feed-pkr.xml   -> Merchant Center Pakistan feed (PKR)

Source of truth: pb:catalog:v1 KV state at /tmp/kv-catalog.json.
Filter: supplierVerified === true, published !== false, priceUsd > 0
(matches the worker's /api/storefront/catalog section1 contract).

Run: python3 scripts/build_storefront_data.py
"""
import json
import os
import shutil

KV_CATALOG = '/tmp/kv-catalog.json'
DIST = '/home/z/my-project/pbwork/dist'
DOWNLOAD = '/home/z/my-project/download'


def sellable(state):
    out = []
    for p in state.get('digitalProducts', []):
        if p.get('published') is False or p.get('supplierVerified') is not True:
            continue
        if float(p.get('priceUsd') or 0) <= 0:
            continue
        out.append(p)
    return out


def main():
    state = json.load(open(KV_CATALOG))
    products = sellable(state)
    print(f"sellable products: {len(products)}")

    out_dir = os.path.join(DIST, 'data')
    os.makedirs(out_dir, exist_ok=True)

    index_path = os.path.join(out_dir, 'storefront-index.json')
    with open(index_path, 'w', encoding='utf-8') as f:
        json.dump({
            'generatedAt': state.get('lastPublishedSyncAt'),
            'total': len(products),
            'products': products,
        }, f, ensure_ascii=False, separators=(',', ':'))
    print(f"storefront-index.json: {os.path.getsize(index_path)/1e6:.2f} MB, "
          f"{len(products)} products")

    shutil.copy(index_path, os.path.join(DOWNLOAD, 'storefront-index.json'))
    print('copied to download/')


if __name__ == '__main__':
    main()
