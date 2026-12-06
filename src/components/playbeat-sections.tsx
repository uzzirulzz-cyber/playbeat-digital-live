'use client';

import { useEffect, useMemo, useRef, useState } from 'react';
import Hls from 'hls.js';
import {
  BadgeCheck,
  Bot,
  Briefcase,
  Building2,
  CalendarClock,
  CheckCircle2,
  ChevronDown,
  Clock,
  ExternalLink,
  Film,
  GraduationCap,
  Landmark,
  LayoutGrid,
  Mail,
  MessageSquareText,
  MonitorPlay,
  Package,
  Radio,
  Send,
  ShieldCheck,
  ShoppingCart,
  Signal,
  Sparkles,
  Store,
  Tv,
  Wallet,
  X,
  Zap,
} from 'lucide-react';
import sectionsData from '@/data/playbeat-sections.json';

/* ─────────────── Types ─────────────── */
interface BusinessService {
  id: string;
  sku: string;
  category: string;
  name: string;
  shortDescription: string;
  recommendedPkr: number;
  optionalUsd: number;
  packageLevel: string;
  deliveryTime: string;
  deliverables: string[];
  featured?: boolean;
  published?: boolean;
}

interface LiveTvChannel {
  id: string;
  name: string;
  category: string;
  country: string;
  language: string;
  quality: string;
  streamType: string;
  streamUrl: string;
  imageUrl: string;
  nowPlaying: string;
  upNext: string;
  tagline: string;
  isLive: boolean;
  published?: boolean;
}

interface LiveTvPlan {
  id: string;
  sku: string;
  name: string;
  lineType: string;
  durationLabel: string;
  originalPriceUsd: number;
  priceUsd: number;
  pricePkr: number;
  channelsCount: string;
  vodLibrary: string;
  connections: number;
  features: string[];
  published?: boolean;
}

const SERVICES = (sectionsData.businessServices as BusinessService[]).filter((s) => s.published !== false);
const CHANNELS = (sectionsData.liveTvChannels as LiveTvChannel[]).filter((c) => c.published !== false);
const PLANS = (sectionsData.liveTvPlans as LiveTvPlan[]).filter((p) => p.published !== false);

const SERVICE_CATEGORIES = [...new Set(SERVICES.map((s) => s.category))];
const CHANNEL_CATEGORIES = [...new Set(CHANNELS.map((c) => c.category))];

function usd(n: number): string {
  return `$${n.toFixed(2)}`;
}
function pkr(n: number): string {
  return `₨${n.toLocaleString('en-US')}`;
}

/* ════════════════ HLS PLAYER ════════════════ */
function HlsPlayer({ src, label }: { src: string; label: string }) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const [status, setStatus] = useState<'loading' | 'live' | 'error'>('loading');

  useEffect(() => {
    const video = videoRef.current;
    if (!video || !src) return;
    let hls: Hls | null = null;
    setStatus('loading');

    if (Hls.isSupported()) {
      hls = new Hls({ enableWorker: true, lowLatencyMode: true, backBufferLength: 60 });
      hls.loadSource(src);
      hls.attachMedia(video);
      hls.on(Hls.Events.MANIFEST_PARSED, () => {
        video.play().catch(() => {
          /* autoplay may be blocked until user interacts */
        });
      });
      hls.on(Hls.Events.FRAG_LOADED, () => setStatus('live'));
      hls.on(Hls.Events.ERROR, (_evt, data) => {
        if (data.fatal) setStatus('error');
      });
    } else if (video.canPlayType('application/vnd.apple.mpegurl')) {
      video.src = src;
      video.addEventListener('loadeddata', () => setStatus('live'), { once: true });
      video.play().catch(() => {});
    } else {
      setStatus('error');
    }

    return () => {
      hls?.destroy();
    };
  }, [src]);

  return (
    <div className="relative w-full aspect-video bg-[#020614] rounded-xl overflow-hidden border border-[#1d4ed855]">
      <video
        ref={videoRef}
        className="w-full h-full object-contain bg-black"
        controls
        playsInline
        muted
        autoPlay
        aria-label={`Live stream: ${label}`}
      />
      {status === 'loading' && (
        <div className="absolute inset-0 grid place-items-center bg-[#02081fc9] pointer-events-none">
          <div className="flex items-center gap-2 text-[12px] font-semibold text-[#c8d3ea]">
            <span className="w-2 h-2 rounded-full bg-[#ffd958] animate-pulse" aria-hidden="true" />
            Connecting to {label}…
          </div>
        </div>
      )}
      {status === 'error' && (
        <div className="absolute inset-0 grid place-items-center bg-[#02081fe6] pointer-events-none p-6 text-center">
          <div>
            <Signal className="w-8 h-8 text-[#ff7b7b] mx-auto" aria-hidden="true" />
            <p className="text-[13px] font-bold text-[#f2f6ff] mt-2">Stream unavailable right now</p>
            <p className="text-[11px] text-[#9eb2db] mt-1">
              This channel&apos;s upstream may be offline — pick another channel below.
            </p>
          </div>
        </div>
      )}
      <span className="absolute top-2.5 left-2.5 rounded-full bg-[#e11d48] px-2.5 py-1 text-[10px] font-extrabold text-white tracking-wider flex items-center gap-1.5">
        <span className="w-1.5 h-1.5 rounded-full bg-white animate-pulse" aria-hidden="true" />
        LIVE
      </span>
    </div>
  );
}

/* ════════════════ SECTION 2 — BUSINESS SERVICES ════════════════ */
interface QuoteForm {
  name: string;
  contact: string;
  message: string;
}

function QuoteModal({
  service,
  onClose,
  onDone,
}: {
  service: BusinessService | null;
  onClose: () => void;
  onDone: (msg: string) => void;
}) {
  const [form, setForm] = useState<QuoteForm>({ name: '', contact: '', message: '' });
  const [sending, setSending] = useState(false);

  if (!service) return null;

  const submit = async () => {
    if (!form.name.trim() || !form.contact.trim()) return;
    setSending(true);
    try {
      const res = await fetch('/api/inquiries', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: form.name.trim(),
          contact: form.contact.trim(),
          serviceId: service.id,
          serviceName: service.name,
          packageLevel: service.packageLevel,
          message: form.message.trim(),
        }),
      });
      if (!res.ok) throw new Error('failed');
      onDone(`Quote request for “${service.name}” received — our team will contact you shortly.`);
      onClose();
    } catch {
      onDone('Could not submit the request. Please try again.');
    } finally {
      setSending(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-[70] grid place-items-center p-4 bg-[#02081fd9]"
      role="dialog"
      aria-modal="true"
      aria-label={`Request a quote for ${service.name}`}
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className="edge-solid rounded-2xl w-full max-w-md p-5 relative">
        <button
          type="button"
          onClick={onClose}
          className="absolute top-3 right-3 w-8 h-8 rounded-full edge grid place-items-center text-[#c8d3ea] hover:text-white cursor-pointer"
          aria-label="Close quote request"
        >
          <X className="w-4 h-4" aria-hidden="true" />
        </button>

        <p className="text-[10.5px] font-bold text-[#ffd958] uppercase tracking-wider flex items-center gap-1.5">
          <Mail className="w-3.5 h-3.5" aria-hidden="true" />
          Playbeat CRM · Request a quote
        </p>
        <h3 className="text-base font-extrabold text-[#f2f6ff] mt-1.5 leading-snug">{service.name}</h3>
        <p className="text-[11px] text-[#9eb2db] mt-0.5 font-mono">
          {service.category} · {service.packageLevel} · delivery {service.deliveryTime}
        </p>

        <div className="space-y-3 mt-4">
          <label className="block">
            <span className="text-[11px] font-bold text-[#c8d3ea]">Your name *</span>
            <input
              type="text"
              value={form.name}
              onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
              placeholder="e.g. Ahmed Raza"
              className="mt-1 w-full h-10 rounded-xl bg-[#030a1fe6] border border-[#1d4ed888] px-3 text-[13px] text-[#f2f6ff] placeholder:text-[#5a6f9b] focus:outline-2 focus:outline-[#ffc928]"
            />
          </label>
          <label className="block">
            <span className="text-[11px] font-bold text-[#c8d3ea]">WhatsApp / Email *</span>
            <input
              type="text"
              value={form.contact}
              onChange={(e) => setForm((f) => ({ ...f, contact: e.target.value }))}
              placeholder="+92 3xx xxxxxxx or you@company.com"
              className="mt-1 w-full h-10 rounded-xl bg-[#030a1fe6] border border-[#1d4ed888] px-3 text-[13px] text-[#f2f6ff] placeholder:text-[#5a6f9b] focus:outline-2 focus:outline-[#ffc928]"
            />
          </label>
          <label className="block">
            <span className="text-[11px] font-bold text-[#c8d3ea]">Project notes</span>
            <textarea
              value={form.message}
              onChange={(e) => setForm((f) => ({ ...f, message: e.target.value }))}
              rows={3}
              placeholder="Tell us about scope, timeline, references…"
              className="mt-1 w-full rounded-xl bg-[#030a1fe6] border border-[#1d4ed888] px-3 py-2 text-[13px] text-[#f2f6ff] placeholder:text-[#5a6f9b] focus:outline-2 focus:outline-[#ffc928] resize-y"
            />
          </label>

          <div className="edge rounded-xl p-3 flex items-center justify-between gap-3">
            <div>
              <p className="text-[10px] uppercase tracking-wide text-[#9eb2db] font-bold">Indicative price</p>
              <p className="text-[#ffd958] font-extrabold font-mono text-lg tabular-nums">
                {pkr(service.recommendedPkr)}
              </p>
              <p className="text-[10px] text-[#c8d3ea] font-mono">≈ {usd(service.optionalUsd)}</p>
            </div>
            <button
              type="button"
              onClick={submit}
              disabled={sending || !form.name.trim() || !form.contact.trim()}
              className="yb rounded-full px-5 h-10 text-[12.5px] font-bold inline-flex items-center gap-2 cursor-pointer disabled:opacity-60"
            >
              <Send className="w-4 h-4" aria-hidden="true" />
              {sending ? 'Sending…' : 'Send Request'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

const CATEGORY_ICONS: Record<string, typeof Briefcase> = {
  'Business Websites': Building2,
  'E-Commerce': ShoppingCart,
  'CRM & Operations': LayoutGrid,
  'Lead Generation': Zap,
  'Real Estate': Landmark,
  Education: GraduationCap,
  'FinTech / Dashboards': Wallet,
  'Admin Systems': ShieldCheck,
  Automation: Bot,
  'Custom Development': Package,
};

export function ServicesSection() {
  const [category, setCategory] = useState<string>('all');
  const [quoteFor, setQuoteFor] = useState<BusinessService | null>(null);
  const [expanded, setExpanded] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const list = useMemo(
    () => (category === 'all' ? SERVICES : SERVICES.filter((s) => s.category === category)),
    [category],
  );

  useEffect(() => {
    if (!notice) return;
    const t = window.setTimeout(() => setNotice(null), 3200);
    return () => window.clearTimeout(t);
  }, [notice]);

  return (
    <section id="section2-services" className="scroll-mt-20 mt-14">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-[#ffc928] text-[12px] font-bold tracking-wider uppercase flex items-center gap-1.5">
            <Briefcase className="w-4 h-4 text-[#ffd958]" aria-hidden="true" />
            PLAYBEAT DIGITAL · SECTION 2
          </p>
          <h2 className="text-[clamp(1.7rem,5vw,2.5rem)] font-extrabold leading-tight mt-1">
            Business <span className="text-[#1ea0ff]">Services</span>
          </h2>
          <p className="mt-1 text-sm font-medium text-[#c8d3ea] max-w-2xl">
            {SERVICES.length} packaged engagements — websites, e-commerce, CRM &amp; operations, dashboards,
            automation and custom builds. Fixed-scope pricing in PKR, quote-backed delivery.
          </p>
        </div>
        <span className="ob rounded-full px-4 h-9 inline-flex items-center gap-2 text-[11.5px] font-bold bg-[#030a1f66]">
          <Clock className="w-3.5 h-3.5 text-[#ffd958]" aria-hidden="true" />
          Quotes answered within 24h
        </span>
      </div>

      <nav aria-label="Service categories" className="flex flex-wrap gap-2 mt-5">
        <button
          type="button"
          onClick={() => setCategory('all')}
          aria-pressed={category === 'all'}
          className={`rounded-full px-3.5 h-8 text-[11.5px] font-bold inline-flex items-center gap-1.5 cursor-pointer transition-colors ${
            category === 'all' ? 'yb' : 'ob bg-[#030a1fe6] hover:bg-[#0b2a8a66] text-[#e6eeff]'
          }`}
        >
          All Services
          <span className={`text-[9.5px] font-mono tabular-nums ${category === 'all' ? 'text-[#26160a]/70' : 'text-[#9eb2db]'}`}>
            {SERVICES.length}
          </span>
        </button>
        {SERVICE_CATEGORIES.map((c) => {
          const Icon = CATEGORY_ICONS[c] || Briefcase;
          const n = SERVICES.filter((s) => s.category === c).length;
          const active = category === c;
          return (
            <button
              key={c}
              type="button"
              onClick={() => setCategory(c)}
              aria-pressed={active}
              className={`rounded-full px-3.5 h-8 text-[11.5px] font-bold inline-flex items-center gap-1.5 cursor-pointer transition-colors ${
                active ? 'yb' : 'ob bg-[#030a1fe6] hover:bg-[#0b2a8a66] text-[#e6eeff]'
              }`}
            >
              <Icon className="w-3.5 h-3.5" aria-hidden="true" />
              {c}
              <span className={`text-[9.5px] font-mono tabular-nums ${active ? 'text-[#26160a]/70' : 'text-[#9eb2db]'}`}>
                {n}
              </span>
            </button>
          );
        })}
      </nav>

      <div className="grid gap-3 mt-5 md:grid-cols-2 xl:grid-cols-3">
        {list.map((s) => {
          const Icon = CATEGORY_ICONS[s.category] || Briefcase;
          const open = expanded === s.id;
          return (
            <article key={s.id} className="edge rounded-xl p-4 flex flex-col hover:border-[#2f8bff] transition-all">
              <div className="flex items-start justify-between gap-2">
                <span className="w-9 h-9 rounded-lg yb grid place-items-center shrink-0">
                  <Icon className="w-4.5 h-4.5" aria-hidden="true" />
                </span>
                <span className="rounded-full border border-[#ffd958]/40 bg-[#ffd958]/10 px-2 py-0.5 text-[#ffd958] text-[10px] font-bold">
                  {s.packageLevel}
                </span>
              </div>
              <h3 className="font-extrabold text-[14px] text-[#f2f6ff] leading-snug mt-2.5">{s.name}</h3>
              <p className="text-[11.5px] text-[#c8d3ea] leading-relaxed mt-1.5">{s.shortDescription}</p>

              <p className="text-[10.5px] text-[#9eb2db] mt-2.5 flex items-center gap-1.5 font-mono">
                <CalendarClock className="w-3.5 h-3.5" aria-hidden="true" />
                Delivery: {s.deliveryTime} · {s.sku}
              </p>

              {open && (
                <ul className="mt-3 space-y-1.5">
                  {s.deliverables.map((d) => (
                    <li key={d} className="text-[11.5px] text-[#e6eeff] flex items-start gap-1.5">
                      <CheckCircle2 className="w-3.5 h-3.5 text-[#1ea0ff] shrink-0 mt-0.5" aria-hidden="true" />
                      {d}
                    </li>
                  ))}
                </ul>
              )}

              <div className="flex items-center justify-between gap-2 mt-auto pt-3">
                <div className="font-mono tabular-nums">
                  <span className="text-[#ffd958] font-extrabold text-[15px]">{pkr(s.recommendedPkr)}</span>
                  <span className="text-[10px] text-[#9eb2db] ml-1.5">≈ {usd(s.optionalUsd)}</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <button
                    type="button"
                    onClick={() => setExpanded(open ? null : s.id)}
                    aria-expanded={open}
                    className="ob rounded-full px-3 h-8 text-[11px] font-bold bg-[#030a1fe6] inline-flex items-center gap-1 cursor-pointer"
                  >
                    Scope
                    <ChevronDown className={`w-3.5 h-3.5 transition-transform ${open ? 'rotate-180' : ''}`} aria-hidden="true" />
                  </button>
                  <button
                    type="button"
                    onClick={() => setQuoteFor(s)}
                    className="yb rounded-full px-4 h-8 text-[11px] font-bold inline-flex items-center cursor-pointer"
                  >
                    Get Quote
                  </button>
                </div>
              </div>
            </article>
          );
        })}
      </div>

      <QuoteModal
        service={quoteFor}
        onClose={() => setQuoteFor(null)}
        onDone={(msg) => setNotice(msg)}
        key={quoteFor?.id || 'none'}
      />

      <div
        role="status"
        aria-live="polite"
        className={`edge-solid rounded-xl px-4 py-3 text-xs font-semibold text-[#f2f6ff] fixed left-1/2 -translate-x-1/2 bottom-6 z-[80] max-w-md transition-all duration-200 ${
          notice ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-2 pointer-events-none'
        }`}
      >
        {notice || ''}
      </div>
    </section>
  );
}

/* ════════════════ SECTION 3 — LIVE TV ════════════════ */
export function LiveTvSection() {
  const [active, setActive] = useState<LiveTvChannel>(CHANNELS[0]);
  const [category, setCategory] = useState<string>('all');
  const playerRef = useRef<HTMLDivElement>(null);

  const list = useMemo(
    () => (category === 'all' ? CHANNELS : CHANNELS.filter((c) => c.category === category)),
    [category],
  );

  const pick = (c: LiveTvChannel) => {
    setActive(c);
    playerRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  };

  return (
    <section id="section3-livetv" className="scroll-mt-20 mt-14">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-[#ffc928] text-[12px] font-bold tracking-wider uppercase flex items-center gap-1.5">
            <Tv className="w-4 h-4 text-[#ffd958]" aria-hidden="true" />
            PLAYBEAT DIGITAL · SECTION 3
          </p>
          <h2 className="text-[clamp(1.7rem,5vw,2.5rem)] font-extrabold leading-tight mt-1">
            PlayBeat <span className="text-[#1ea0ff]">LIVE TV</span>
          </h2>
          <p className="mt-1 text-sm font-medium text-[#c8d3ea] max-w-2xl">
            {CHANNELS.length} worldwide channels streaming in-browser now — news, sports, cinema, kids — plus
            Xtream/M3U line plans for {PLANS[0]?.channelsCount || '12,000+'} channels.
          </p>
        </div>
        <a
          href="https://stream.playbeattv.buzz"
          target="_blank"
          rel="noopener noreferrer"
          className="ob rounded-full px-5 h-10 inline-flex items-center gap-2 text-[12px] font-bold bg-[#030a1f66] hover:bg-[#0b2a8a66]"
        >
          <ExternalLink className="w-4 h-4 text-[#ffd958]" aria-hidden="true" />
          Open full PlayBeat TV app
        </a>
      </div>

      <div className="grid lg:grid-cols-[1.5fr_1fr] gap-4 mt-5 items-start" ref={playerRef}>
        <div className="edge rounded-2xl p-3">
          <HlsPlayer src={active.streamUrl} label={active.name} />
          <div className="p-2 pt-3">
            <h3 className="font-extrabold text-[15px] text-[#f2f6ff]">{active.name}</h3>
            <p className="text-[11.5px] text-[#c8d3ea] mt-1">{active.tagline}</p>
            <dl className="grid grid-cols-2 gap-2 mt-3 text-[11px]">
              <div className="edge rounded-lg px-3 py-2">
                <dt className="text-[9.5px] uppercase tracking-wide text-[#9eb2db] font-bold">Now playing</dt>
                <dd className="text-[#f2f6ff] font-semibold mt-0.5 leading-snug">{active.nowPlaying}</dd>
              </div>
              <div className="edge rounded-lg px-3 py-2">
                <dt className="text-[9.5px] uppercase tracking-wide text-[#9eb2db] font-bold">Up next</dt>
                <dd className="text-[#f2f6ff] font-semibold mt-0.5 leading-snug">{active.upNext}</dd>
              </div>
            </dl>
            <p className="text-[10.5px] text-[#9eb2db] mt-2.5 font-mono">
              {active.country} · {active.language} · {active.quality} · {active.streamType}
            </p>
          </div>
        </div>

        <div className="edge rounded-2xl p-3">
          <p className="text-[10.5px] font-bold text-[#ffd958] uppercase tracking-wider flex items-center gap-1.5 px-1">
            <Radio className="w-3.5 h-3.5" aria-hidden="true" />
            Channel guide · {list.length} live
          </p>
          <nav aria-label="Live TV categories" className="flex flex-wrap gap-1.5 mt-2.5 px-1">
            {['all', ...CHANNEL_CATEGORIES].map((c) => (
              <button
                key={c}
                type="button"
                onClick={() => setCategory(c)}
                aria-pressed={category === c}
                className={`rounded-full px-2.5 h-7 text-[10.5px] font-bold inline-flex items-center cursor-pointer transition-colors ${
                  category === c ? 'yb' : 'ob bg-[#030a1fe6] hover:bg-[#0b2a8a66] text-[#e6eeff]'
                }`}
              >
                {c === 'all' ? 'All' : c}
              </button>
            ))}
          </nav>
          <ul className="mt-3 space-y-1.5 max-h-[380px] overflow-y-auto pb-scroll pr-1">
            {list.map((c) => {
              const isActive = active.id === c.id;
              return (
                <li key={c.id}>
                  <button
                    type="button"
                    onClick={() => pick(c)}
                    aria-pressed={isActive}
                    className={`w-full text-left rounded-xl px-3 py-2.5 flex items-center gap-3 transition-colors cursor-pointer ${
                      isActive ? 'bg-[#0b2a8a99] border border-[#2f8bff99]' : 'hover:bg-[#0b2a8a55] border border-transparent'
                    }`}
                  >
                    <span className="w-8 h-8 rounded-lg bg-[#07163f] border border-[#1d4ed866] grid place-items-center shrink-0">
                      <MonitorPlay className="w-4 h-4 text-[#1ea0ff]" aria-hidden="true" />
                    </span>
                    <span className="min-w-0 flex-1">
                      <span className="block text-[12.5px] font-bold text-[#f2f6ff] truncate">{c.name}</span>
                      <span className="block text-[10px] text-[#9eb2db] font-mono truncate">
                        {c.category} · {c.country} · {c.quality}
                      </span>
                    </span>
                    {c.isLive && (
                      <span className="rounded-full bg-[#e11d48]/15 border border-[#e11d48]/50 px-1.5 py-0.5 text-[9px] font-extrabold text-rose-300 tracking-wider shrink-0">
                        LIVE
                      </span>
                    )}
                  </button>
                </li>
              );
            })}
          </ul>
        </div>
      </div>

      {/* Xtream / M3U plans */}
      <div className="grid md:grid-cols-3 gap-3 mt-4">
        {PLANS.map((p) => (
          <article key={p.id} className="edge rounded-xl p-4 flex flex-col">
            <div className="flex items-center justify-between gap-2">
              <span className="rounded-full border border-[#1ea0ff]/40 bg-[#1ea0ff]/10 px-2 py-0.5 text-[#7fb8ff] text-[10px] font-bold">
                {p.lineType} · {p.connections} {p.connections === 1 ? 'connection' : 'connections'}
              </span>
              {p.originalPriceUsd > p.priceUsd && (
                <span className="rounded bg-[#ffd958]/15 border border-[#ffd958]/40 px-1.5 py-0.5 text-[#ffd958] font-mono tabular-nums text-[10px]">
                  -{Math.round(((p.originalPriceUsd - p.priceUsd) / p.originalPriceUsd) * 100)}%
                </span>
              )}
            </div>
            <h3 className="font-extrabold text-[14px] text-[#f2f6ff] mt-2.5 leading-snug">{p.name}</h3>
            <p className="text-[10.5px] text-[#9eb2db] font-mono mt-1">
              {p.channelsCount} · {p.vodLibrary}
            </p>
            <div className="flex items-baseline gap-1.5 font-mono tabular-nums mt-2.5">
              <span className="text-[#ffd958] font-extrabold text-lg">{usd(p.priceUsd)}</span>
              {p.originalPriceUsd > p.priceUsd && (
                <span className="text-[10.5px] text-[#9eb2db] line-through">{usd(p.originalPriceUsd)}</span>
              )}
              <span className="text-[10px] text-[#c8d3ea]">/ {p.durationLabel}</span>
            </div>
            <p className="text-[10.5px] text-[#c8d3ea] font-mono">{pkr(p.pricePkr)}</p>
            <ul className="mt-3 space-y-1.5">
              {p.features.map((f) => (
                <li key={f} className="text-[11px] text-[#e6eeff] flex items-start gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 text-[#1ea0ff] shrink-0 mt-0.5" aria-hidden="true" />
                  {f}
                </li>
              ))}
            </ul>
            <a
              href="#section2-services"
              className="yb rounded-full w-full h-9 text-[12px] font-bold mt-auto inline-flex items-center justify-center gap-2 cursor-pointer"
              aria-label={`Order ${p.name} via the quote form`}
            >
              <Zap className="w-3.5 h-3.5" aria-hidden="true" />
              Order this line
            </a>
          </article>
        ))}
      </div>
    </section>
  );
}

/* ════════════════ SECTION 4 — AI CHAT BOX ════════════════ */
export function AiChatSection() {
  return (
    <section id="section4-ai-chatbox" className="scroll-mt-20 mt-14 mb-4">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-[#ffc928] text-[12px] font-bold tracking-wider uppercase flex items-center gap-1.5">
            <MessageSquareText className="w-4 h-4 text-[#ffd958]" aria-hidden="true" />
            PLAYBEAT DIGITAL · SECTION 4
          </p>
          <h2 className="text-[clamp(1.7rem,5vw,2.5rem)] font-extrabold leading-tight mt-1">
            AI <span className="text-[#1ea0ff]">CHAT BOX</span>
          </h2>
          <p className="mt-1 text-sm font-medium text-[#c8d3ea] max-w-2xl">
            Your PlayBeat creative AI workspace — chat, explore creative modes and build ideas in one place,
            embedded right here under the same roof.
          </p>
        </div>
        <a
          href="https://chat.playbeat.digital"
          target="_blank"
          rel="noopener noreferrer"
          className="ob rounded-full px-5 h-10 inline-flex items-center gap-2 text-[12px] font-bold bg-[#030a1f66] hover:bg-[#0b2a8a66]"
        >
          <ExternalLink className="w-4 h-4 text-[#ffd958]" aria-hidden="true" />
          Open AI Studio
        </a>
      </div>

      <div className="grid sm:grid-cols-3 gap-3 mt-5">
        {[
          { icon: Sparkles, title: 'Creative modes', desc: 'Draft, rewrite and brainstorm with tuned AI presets.' },
          { icon: Film, title: 'Content studio', desc: 'Scripts, captions and campaign copy in a single thread.' },
          { icon: Store, title: 'Store assistant', desc: 'Ask for product picks from the digital catalog instantly.' },
        ].map(({ icon: Icon, title, desc }) => (
          <div key={title} className="edge rounded-xl p-4 flex items-start gap-3">
            <span className="w-9 h-9 rounded-lg yb grid place-items-center shrink-0">
              <Icon className="w-4.5 h-4.5" aria-hidden="true" />
            </span>
            <div>
              <p className="text-[12.5px] font-extrabold text-[#f2f6ff]">{title}</p>
              <p className="text-[11px] text-[#c8d3ea] mt-0.5 leading-relaxed">{desc}</p>
            </div>
          </div>
        ))}
      </div>

      <div className="edge rounded-2xl overflow-hidden mt-4 bg-[#020614]">
        <iframe
          src="https://chat.playbeat.digital"
          title="PlayBeat AI Chat Box"
          className="block w-full border-0 bg-[#020614]"
          style={{ height: 'min(78vh, 960px)', minHeight: '680px' }}
          allow="microphone; autoplay; clipboard-read; clipboard-write; fullscreen"
          allowFullScreen
          loading="lazy"
          referrerPolicy="strict-origin-when-cross-origin"
        />
      </div>
      <p className="px-1 text-[11px] text-[#9eb2db] mt-2 flex items-center gap-1.5">
        <BadgeCheck className="w-3.5 h-3.5 text-[#1ea0ff]" aria-hidden="true" />
        If Google sign-in is blocked inside the embedded window, use Open AI Studio to sign in directly.
      </p>
    </section>
  );
}
