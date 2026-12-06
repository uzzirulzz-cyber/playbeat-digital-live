import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';

export const dynamic = 'force-dynamic';

interface CatalogProduct {
  priceUsd: number;
  pricePkr: number;
  discountPercent: number;
  stockStatus: string;
  group: string;
  subcategory: string;
}

interface Catalog {
  meta: {
    uniqueProducts?: number;
    inStock?: number;
    deals40plus?: number;
    extractedAt?: string;
    source?: string;
  };
  products: CatalogProduct[];
}

function loadCatalog(): Catalog | null {
  const file = path.join(process.cwd(), 'data', 'ef-products-full.json');
  try {
    if (fs.existsSync(file)) return JSON.parse(fs.readFileSync(file, 'utf8')) as Catalog;
  } catch {
    /* ignore */
  }
  return null;
}

function loadSections(): {
  businessServices?: unknown[];
  liveTvChannels?: unknown[];
  liveTvPlans?: unknown[];
} {
  const file = path.join(process.cwd(), 'src', 'data', 'playbeat-sections.json');
  try {
    if (fs.existsSync(file)) return JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch {
    /* ignore */
  }
  return {};
}

function loadInquiriesCount(): { total: number; open: number } {
  const file = path.join(process.cwd(), 'data', 'inquiries.json');
  try {
    if (fs.existsSync(file)) {
      const list = JSON.parse(fs.readFileSync(file, 'utf8'));
      if (Array.isArray(list)) {
        return {
          total: list.length,
          open: list.filter((i: { status?: string }) => i.status === 'New' || i.status === 'Contacted').length,
        };
      }
    }
  } catch {
    /* ignore */
  }
  return { total: 0, open: 0 };
}

export async function GET() {
  const catalog = loadCatalog();
  const sections = loadSections();
  const inquiries = loadInquiriesCount();

  const products = catalog?.products || [];
  const inStock = products.filter((p) => p.stockStatus === 'In Stock').length;
  const deals = products.filter((p) => p.discountPercent >= 40).length;
  const under25 = products.filter((p) => p.priceUsd > 0 && p.priceUsd <= 25).length;
  const groupCounts: Record<string, number> = {};
  for (const p of products) groupCounts[p.group] = (groupCounts[p.group] || 0) + 1;

  return NextResponse.json({
    digital: {
      totalProducts: catalog?.meta?.uniqueProducts ?? products.length,
      liveRecords: products.length,
      inStock,
      deals40plus: catalog?.meta?.deals40plus ?? deals,
      under25,
      groups: groupCounts,
      source: catalog?.meta?.source || 'ElectronicFirst Worldwide',
      extractedAt: catalog?.meta?.extractedAt || null,
    },
    services: { total: Array.isArray(sections.businessServices) ? sections.businessServices.length : 0 },
    liveTv: {
      channels: Array.isArray(sections.liveTvChannels) ? sections.liveTvChannels.length : 0,
      plans: Array.isArray(sections.liveTvPlans) ? sections.liveTvPlans.length : 0,
    },
    crm: inquiries,
    generatedAt: new Date().toISOString(),
  });
}
