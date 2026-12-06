'use client';

import { useCallback, useEffect, useState } from 'react';
import Link from 'next/link';
import {
  ArrowLeft,
  BadgeCheck,
  Bot,
  Briefcase,
  ExternalLink,
  Flame,
  Gamepad2,
  Inbox,
  LayoutGrid,
  Package,
  RefreshCw,
  Search,
  ShieldCheck,
  Tv,
} from 'lucide-react';

/* ─────────────── Types ─────────────── */
interface Stats {
  digital: {
    totalProducts: number;
    liveRecords: number;
    inStock: number;
    deals40plus: number;
    under25: number;
    groups: Record<string, number>;
    source: string;
    extractedAt: string | null;
  };
  services: { total: number };
  liveTv: { channels: number; plans: number };
  crm: { total: number; open: number };
  generatedAt: string;
}

interface Inquiry {
  id: string;
  name: string;
  contact: string;
  serviceName: string;
  packageLevel: string | null;
  message: string;
  status: string;
  createdAt: string;
}

interface AdminProduct {
  sku: string;
  publicCode: string | null;
  name: string;
  group: string;
  subcategory: string;
  platform: string;
  region: string;
  priceUsd: number;
  pricePkr: number;
  discountPercent: number;
  stockStatus: string;
  productUrl: string;
}

const STATUSES = ['New', 'Contacted', 'Quoted', 'Won', 'Lost'];

const STATUS_STYLE: Record<string, string> = {
  New: 'bg-[#1ea0ff]/15 border-[#1ea0ff]/50 text-[#7fb8ff]',
  Contacted: 'bg-[#ffd958]/15 border-[#ffd958]/50 text-[#ffd958]',
  Quoted: 'bg-[#a78bfa]/15 border-[#a78bfa]/50 text-[#c4b5fd]',
  Won: 'bg-[#22c55e]/15 border-[#22c55e]/50 text-[#86efac]',
  Lost: 'bg-[#ef4444]/15 border-[#ef4444]/50 text-[#fca5a5]',
};

function usd(n: number): string {
  return `$${n.toFixed(2)}`;
}

export default function AdminPage() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [inquiries, setInquiries] = useState<Inquiry[]>([]);
  const [products, setProducts] = useState<AdminProduct[]>([]);
  const [totalProducts, setTotalProducts] = useState(0);
  const [searchInput, setSearchInput] = useState('');
  const [search, setSearch] = useState('');
  const [busy, setBusy] = useState(false);
  const [toast, setToast] = useState<string | null>(null);

  useEffect(() => {
    if (!toast) return;
    const t = window.setTimeout(() => setToast(null), 3000);
    return () => window.clearTimeout(t);
  }, [toast]);

  useEffect(() => {
    const t = window.setTimeout(() => setSearch(searchInput.trim()), 350);
    return () => window.clearTimeout(t);
  }, [searchInput]);

  const refresh = useCallback(async () => {
    setBusy(true);
    try {
      const [statsRes, inqRes] = await Promise.all([fetch('/api/admin/stats'), fetch('/api/inquiries')]);
      if (statsRes.ok) setStats(await statsRes.json());
      if (inqRes.ok) {
        const data = await inqRes.json();
        setInquiries(data.inquiries || []);
      }
    } catch {
      setToast('Could not refresh admin data.');
    } finally {
      setBusy(false);
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  /* product browser */
  useEffect(() => {
    const params = new URLSearchParams({ search, pageSize: '30', page: '1', sort: 'featured' });
    fetch(`/api/products?${params.toString()}`)
      .then((r) => r.json())
      .then((data) => {
        setProducts(data.products || []);
        setTotalProducts(data.total || 0);
      })
      .catch(() => setToast('Could not load products.'));
  }, [search]);

  const updateStatus = async (id: string, status: string) => {
    const res = await fetch('/api/inquiries', {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id, status }),
    });
    if (res.ok) {
      setInquiries((list) => list.map((i) => (i.id === id ? { ...i, status } : i)));
      setToast(`Lead marked as ${status}.`);
    } else {
      setToast('Status update failed.');
    }
  };

  const kpis = stats
    ? [
        { icon: Gamepad2, label: 'Digital products', value: stats.digital.totalProducts.toLocaleString(), sub: stats.digital.source },
        { icon: Package, label: 'In stock now', value: stats.digital.inStock.toLocaleString(), sub: `${stats.digital.under25.toLocaleString()} keys under $25` },
        { icon: Flame, label: 'Deals 40%+', value: stats.digital.deals40plus.toLocaleString(), sub: 'heavy-discount catalog' },
        { icon: Briefcase, label: 'Business services', value: String(stats.services.total), sub: 'Section 2 packages' },
        { icon: Tv, label: 'Live TV channels', value: String(stats.liveTv.channels), sub: `${stats.liveTv.plans} Xtream plans` },
        { icon: Inbox, label: 'CRM leads', value: String(stats.crm.total), sub: `${stats.crm.open} open` },
      ]
    : [];

  return (
    <div className="min-h-screen flex flex-col pb-theme text-foreground">
      {/* header */}
      <header className="edge-solid border-b border-[#1d4ed855] sticky top-0 z-40">
        <div className="max-w-[1180px] mx-auto px-4 sm:px-6 h-14 flex items-center gap-3">
          <Link
            href="/"
            className="ob rounded-full h-9 px-3 inline-flex items-center gap-1.5 text-[12px] font-bold bg-[#030a1fe6] cursor-pointer"
          >
            <ArrowLeft className="w-4 h-4" aria-hidden="true" />
            Storefront
          </Link>
          <span className="w-8 h-8 rounded-lg yb grid place-items-center">
            <ShieldCheck className="w-4.5 h-4.5" aria-hidden="true" />
          </span>
          <div>
            <p className="font-extrabold text-[14px] leading-tight">
              PLAYBEAT <span className="text-[#1ea0ff]">ADMIN &amp; CRM</span>
            </p>
            <p className="text-[10px] text-[#9eb2db] font-mono leading-tight">izoko console · internal use</p>
          </div>
          <div className="flex-1" />
          <button
            type="button"
            onClick={refresh}
            disabled={busy}
            className="ob rounded-full h-9 px-3.5 inline-flex items-center gap-1.5 text-[12px] font-bold bg-[#030a1fe6] cursor-pointer disabled:opacity-60"
          >
            <RefreshCw className={`w-4 h-4 ${busy ? 'animate-spin' : ''}`} aria-hidden="true" />
            Refresh
          </button>
        </div>
      </header>

      <main className="max-w-[1180px] w-full mx-auto px-4 sm:px-6 py-6 flex-1 space-y-8">
        {/* KPI cards */}
        <section aria-label="Key metrics" className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-3">
          {kpis.map(({ icon: Icon, label, value, sub }) => (
            <div key={label} className="edge rounded-xl p-4">
              <Icon className="w-4.5 h-4.5 text-[#1ea0ff]" aria-hidden="true" />
              <p className="text-xl font-extrabold text-[#f2f6ff] tabular-nums mt-2">{value}</p>
              <p className="text-[10.5px] font-bold text-[#c8d3ea] mt-0.5">{label}</p>
              <p className="text-[9.5px] text-[#9eb2db] mt-0.5 truncate">{sub}</p>
            </div>
          ))}
          {!stats && <p className="text-[12px] text-[#9eb2db] col-span-full">Loading catalog metrics…</p>}
        </section>

        {/* CRM — inquiries */}
        <section aria-label="CRM leads">
          <h2 className="text-base font-extrabold text-[#f2f6ff] flex items-center gap-2">
            <Inbox className="w-4.5 h-4.5 text-[#ffd958]" aria-hidden="true" />
            CRM · Service quote requests
            <span className="text-[11px] font-mono text-[#9eb2db]">({inquiries.length})</span>
          </h2>
          {inquiries.length === 0 ? (
            <div className="edge rounded-xl p-6 mt-3 text-center">
              <Bot className="w-8 h-8 text-[#1ea0ff55] mx-auto" aria-hidden="true" />
              <p className="text-[12.5px] text-[#c8d3ea] mt-2">
                No leads yet. Quote requests from Section 2 land here automatically.
              </p>
            </div>
          ) : (
            <div className="edge rounded-xl mt-3 overflow-x-auto">
              <table className="w-full text-left text-[12px] min-w-[720px]">
                <thead>
                  <tr className="border-b border-[#1d4ed855] text-[10px] uppercase tracking-wide text-[#9eb2db]">
                    <th className="px-3 py-2.5 font-bold">Received</th>
                    <th className="px-3 py-2.5 font-bold">Lead</th>
                    <th className="px-3 py-2.5 font-bold">Service</th>
                    <th className="px-3 py-2.5 font-bold">Message</th>
                    <th className="px-3 py-2.5 font-bold">Status</th>
                  </tr>
                </thead>
                <tbody>
                  {inquiries.map((i) => (
                    <tr key={i.id} className="border-b border-[#1d4ed833] last:border-0 align-top">
                      <td className="px-3 py-2.5 text-[#9eb2db] font-mono text-[10.5px] whitespace-nowrap">
                        {new Date(i.createdAt).toLocaleString('en-US', {
                          month: 'short',
                          day: 'numeric',
                          hour: '2-digit',
                          minute: '2-digit',
                        })}
                      </td>
                      <td className="px-3 py-2.5">
                        <p className="font-bold text-[#f2f6ff]">{i.name}</p>
                        <p className="text-[11px] text-[#1ea0ff]">{i.contact}</p>
                      </td>
                      <td className="px-3 py-2.5">
                        <p className="text-[#f2f6ff] font-semibold">{i.serviceName}</p>
                        {i.packageLevel && (
                          <span className="text-[10px] text-[#ffd958] font-mono">{i.packageLevel}</span>
                        )}
                      </td>
                      <td className="px-3 py-2.5 text-[#c8d3ea] max-w-[260px]">
                        {i.message || <span className="text-[#5a6f9b]">—</span>}
                      </td>
                      <td className="px-3 py-2.5">
                        <select
                          value={i.status}
                          onChange={(e) => updateStatus(i.id, e.target.value)}
                          aria-label={`Status for lead from ${i.name}`}
                          className={`rounded-full px-2.5 py-1 text-[10.5px] font-bold border cursor-pointer focus:outline-2 focus:outline-[#ffc928] ${
                            STATUS_STYLE[i.status] || 'border-[#1d4ed888] text-[#f2f6ff] bg-[#030a1fe6]'
                          }`}
                        >
                          {STATUSES.map((s) => (
                            <option key={s} value={s} className="bg-[#09194b] text-[#f2f6ff]">
                              {s}
                            </option>
                          ))}
                        </select>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>

        {/* Product browser */}
        <section aria-label="Digital catalog browser">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2 className="text-base font-extrabold text-[#f2f6ff] flex items-center gap-2">
              <LayoutGrid className="w-4.5 h-4.5 text-[#ffd958]" aria-hidden="true" />
              Digital catalog browser
              <span className="text-[11px] font-mono text-[#9eb2db]">({totalProducts.toLocaleString()} matches)</span>
            </h2>
            <div className="relative w-64">
              <Search className="w-4 h-4 absolute left-2.5 top-1/2 -translate-y-1/2 text-[#7fa3d9]" aria-hidden="true" />
              <input
                type="search"
                value={searchInput}
                onChange={(e) => setSearchInput(e.target.value)}
                placeholder="Search 6,500+ products…"
                aria-label="Search products"
                className="w-full h-9 rounded-full bg-[#030a1fe6] border border-[#1d4ed888] pl-8 pr-3 text-[12.5px] text-[#f2f6ff] placeholder:text-[#7fa3d9] focus:outline-2 focus:outline-[#ffc928]"
              />
            </div>
          </div>

          <div className="edge rounded-xl mt-3 overflow-x-auto">
            <table className="w-full text-left text-[12px] min-w-[760px]">
              <thead>
                <tr className="border-b border-[#1d4ed855] text-[10px] uppercase tracking-wide text-[#9eb2db]">
                  <th className="px-3 py-2.5 font-bold">Code</th>
                  <th className="px-3 py-2.5 font-bold">Product</th>
                  <th className="px-3 py-2.5 font-bold">Group</th>
                  <th className="px-3 py-2.5 font-bold">Price</th>
                  <th className="px-3 py-2.5 font-bold">Stock</th>
                  <th className="px-3 py-2.5 font-bold">Supplier</th>
                </tr>
              </thead>
              <tbody>
                {products.map((p) => (
                  <tr key={p.sku} className="border-b border-[#1d4ed833] last:border-0">
                    <td className="px-3 py-2 font-mono text-[10.5px] text-[#9eb2db] whitespace-nowrap">
                      {p.publicCode || p.sku.slice(0, 12)}
                    </td>
                    <td className="px-3 py-2 text-[#f2f6ff] font-semibold max-w-[320px] truncate">{p.name}</td>
                    <td className="px-3 py-2 text-[#c8d3ea] text-[11px]">
                      {p.group}
                      <span className="text-[#5a6f9b]"> · {p.subcategory}</span>
                    </td>
                    <td className="px-3 py-2 font-mono tabular-nums whitespace-nowrap">
                      <span className="text-[#ffd958] font-bold">{usd(p.priceUsd)}</span>
                      {p.discountPercent > 0 && (
                        <span className="text-[10px] text-[#9eb2db] ml-1.5">-{p.discountPercent}%</span>
                      )}
                    </td>
                    <td className="px-3 py-2">
                      <span
                        className={`rounded-full px-2 py-0.5 text-[10px] font-bold border ${
                          p.stockStatus === 'In Stock'
                            ? 'bg-[#22c55e]/10 border-[#22c55e]/40 text-[#86efac]'
                            : 'bg-[#ef4444]/10 border-[#ef4444]/40 text-[#fca5a5]'
                        }`}
                      >
                        {p.stockStatus}
                      </span>
                    </td>
                    <td className="px-3 py-2">
                      <a
                        href={p.productUrl}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-[#1ea0ff] font-bold inline-flex items-center gap-1 hover:underline"
                      >
                        EF
                        <ExternalLink className="w-3 h-3" aria-hidden="true" />
                      </a>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="text-[10.5px] text-[#9eb2db] mt-2 flex items-center gap-1.5">
            <BadgeCheck className="w-3.5 h-3.5 text-[#1ea0ff]" aria-hidden="true" />
            Supplier prices mirrored from ElectronicFirst at extraction time
            {stats?.digital.extractedAt ? ` (${new Date(stats.digital.extractedAt).toLocaleDateString('en-US')})` : ''} —
            re-sync through the GameVault Partner API for live rates.
          </p>
        </section>
      </main>

      <footer className="edge-solid border-t border-[#1d4ed855] py-3 text-center text-[10.5px] text-[#9eb2db]">
        Playbeat Admin &amp; CRM (Izoko console) · storefront data refreshed {stats ? new Date(stats.generatedAt).toLocaleTimeString('en-US') : '—'} ·
        <Link href="/" className="text-[#1ea0ff] font-bold ml-1 hover:underline">
          back to storefront
        </Link>
      </footer>

      {/* toast */}
      <div
        role="status"
        aria-live="polite"
        className={`edge-solid rounded-xl px-4 py-3 text-xs font-semibold text-[#f2f6ff] fixed right-4 bottom-4 z-[80] max-w-sm transition-all duration-200 ${
          toast ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-2 pointer-events-none'
        }`}
      >
        {toast}
      </div>
    </div>
  );
}
