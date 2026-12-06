import { NextRequest, NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';

export const dynamic = 'force-dynamic';

interface EfProduct {
  sku: string;
  publicCode: string | null;
  name: string;
  category: string;
  group: string;
  subcategory: string;
  platform: string;
  region: string;
  originalPriceUsd: number;
  priceUsd: number;
  pricePkr: number;
  discountPercent: number;
  stockCount: number;
  stockStatus: string;
  deliveryType: string;
  productUrl: string;
  imageUrl: string | null;
  description: string;
  activationGuide: string;
  sourceCategories?: string[];
  featured?: boolean;
}

interface Catalog {
  meta: Record<string, unknown>;
  products: EfProduct[];
}

let cache: Catalog | null = null;

function loadCatalog(): Catalog {
  if (cache) return cache;
  const candidates = [
    path.join(process.cwd(), 'data', 'ef-products-full.json'),
    path.join(process.cwd(), 'download', 'ef-products-catalog.json'),
  ];
  for (const file of candidates) {
    try {
      if (fs.existsSync(file)) {
        cache = JSON.parse(fs.readFileSync(file, 'utf8')) as Catalog;
        return cache;
      }
    } catch {
      // try next candidate
    }
  }
  cache = { meta: {}, products: [] };
  return cache;
}

function searchHay(p: EfProduct): string {
  return `${p.name} ${p.platform} ${p.region} ${p.publicCode || ''} ${p.subcategory} ${p.group}`.toLowerCase();
}

function quickFilters(p: EfProduct, deals: boolean, under25: boolean): boolean {
  if (deals && p.discountPercent < 40) return false;
  if (under25 && p.priceUsd > 25) return false;
  return true;
}

export async function GET(req: NextRequest) {
  const { products } = loadCatalog();
  const sp = req.nextUrl.searchParams;
  const group = sp.get('group') || 'all';
  const sub = sp.get('sub') || 'all';
  const q = (sp.get('search') || '').trim();
  const sort = sp.get('sort') || 'featured';
  const deals = sp.get('deals') === '1';
  const under25 = sp.get('under25') === '1';
  const page = Math.max(1, parseInt(sp.get('page') || '1', 10) || 1);
  const pageSize = Math.min(120, Math.max(1, parseInt(sp.get('pageSize') || '60', 10) || 60));

  const matches = (p: EfProduct) => {
    if (group !== 'all' && p.group !== group) return false;
    if (sub !== 'all' && p.subcategory !== sub) return false;
    if (!quickFilters(p, deals, under25)) return false;
    if (!q) return true;
    const hay = searchHay(p);
    return q.toLowerCase().split(/\s+/).every((tok) => hay.includes(tok));
  };

  const filtered = products.filter(matches);

  const sorted = [...filtered];
  if (sort === 'price-asc') sorted.sort((a, b) => a.priceUsd - b.priceUsd);
  else if (sort === 'price-desc') sorted.sort((a, b) => b.priceUsd - a.priceUsd);
  else if (sort === 'name') sorted.sort((a, b) => a.name.localeCompare(b.name));
  else if (sort === 'discount') sorted.sort((a, b) => b.discountPercent - a.discountPercent);
  else {
    // featured: in-stock $>0 heavy deals first, then discount, then price; dead ($0) listings last
    const dead = (p: EfProduct) => (p.priceUsd <= 0 ? 2 : p.stockStatus !== 'In Stock' ? 1 : 0);
    sorted.sort(
      (a, b) =>
        dead(a) - dead(b) ||
        (Number(b.discountPercent >= 40) - Number(a.discountPercent >= 40)) ||
        (b.discountPercent - a.discountPercent) ||
        (a.priceUsd - b.priceUsd),
    );
  }

  // Facet counts on the search + quick-filter base (group-agnostic).
  const facetBase = products.filter(
    (p) => quickFilters(p, deals, under25) && (!q || q.toLowerCase().split(/\s+/).every((tok) => searchHay(p).includes(tok))),
  );
  const groupFacets: Record<string, number> = {};
  const subFacets: Record<string, Record<string, number>> = {};
  for (const p of facetBase) {
    groupFacets[p.group] = (groupFacets[p.group] || 0) + 1;
    (subFacets[p.group] ||= {});
    subFacets[p.group][p.subcategory] = (subFacets[p.group][p.subcategory] || 0) + 1;
  }

  const start = (page - 1) * pageSize;
  const slice = sorted.slice(start, start + pageSize);

  return NextResponse.json({
    products: slice,
    total: filtered.length,
    page,
    pageSize,
    totalPages: Math.max(1, Math.ceil(filtered.length / pageSize)),
    facets: {
      groups: groupFacets,
      subs: subFacets,
      deals: facetBase.filter((p) => p.discountPercent >= 40).length,
      under25: facetBase.filter((p) => p.priceUsd <= 25).length,
    },
    meta: {
      catalog: 'ElectronicFirst Worldwide',
      extractedAt: (loadCatalog().meta as { extractedAt?: string })?.extractedAt || null,
      lastPublishedSyncAt: new Date().toISOString().slice(0, 10),
    },
  });
}
