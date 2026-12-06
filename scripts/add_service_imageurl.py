#!/usr/bin/env python3
"""Add imageUrl to all 32 businessServices in the Playbeat catalog.

Service visuals live at /img/services/<key>.jpg where <key> is the SKU suffix
lowercased (PB-SVC-BW-CORP -> bw-corp). Run AFTER compress_images.py has
produced the JPEGs; path assignment is deterministic so it can run anytime.
"""
import json
import sys

CATALOG = '/home/z/my-project/creed-repo/data/playbeat-catalog.json'
SEED = '/home/z/my-project/creed-repo/deploy/catalog-seed.json'
PUBLIC_INDEX = '/home/z/my-project/creed-repo/public/data/storefront-index.json'

PREFIX = 'PB-SVC-'


def img_for(sku: str) -> str:
    key = sku.replace(PREFIX, '').lower()
    return f'/img/services/{key}.jpg'


def apply(svc_list):
    n = 0
    for s in svc_list:
        sku = s.get('sku', '')
        if not sku.startswith(PREFIX):
            continue
        s['imageUrl'] = img_for(sku)
        n += 1
    return n


def main():
    with open(CATALOG, 'r', encoding='utf-8') as f:
        data = json.load(f)
    n = apply(data.get('businessServices', []))
    with open(CATALOG, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f'catalog: {n} services got imageUrl')

    # Keep the deploy seed in sync so fresh KV fallbacks carry visuals too.
    try:
        with open(SEED, 'r', encoding='utf-8') as f:
            seed = json.load(f)
        ns = apply(seed.get('businessServices', []))
        with open(SEED, 'w', encoding='utf-8') as f:
            json.dump(seed, f, ensure_ascii=False, indent=2)
        print(f'seed: {ns} services got imageUrl')
    except FileNotFoundError:
        print('seed file missing, skipped')

    # Sanity report
    missing = [s['sku'] for s in data['businessServices'] if not s.get('imageUrl')]
    if missing:
        print('MISSING:', missing)
        sys.exit(1)
    print('all services now have visuals')


if __name__ == '__main__':
    main()
