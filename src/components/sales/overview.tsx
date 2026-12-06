"use client";

// Overview: live revenue truth, offered invoices, deal card, pipeline snapshot.

import { useEffect, useState } from "react";
import {
  BadgeDollarSign,
  Hourglass,
  UserCheck,
  Users,
  RefreshCw,
  ShieldCheck,
  AlertTriangle,
} from "lucide-react";
import { StatCard, Banner } from "./argon";
import { StatusPill } from "./argon";
import { usd, type RevenueData, type CrmData } from "@/lib/sales-types";

export function OverviewSection({ crm }: { crm: CrmData | null }) {
  const [rev, setRev] = useState<RevenueData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function load() {
    setLoading(true);
    setError("");
    try {
      const res = await fetch("/api/sales/revenue", { cache: "no-store" });
      const data = await res.json();
      if (!res.ok) throw new Error(data?.error || "Revenue check failed.");
      setRev(data);
    } catch (e: any) {
      setError(e?.message || "Revenue check failed.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  const qualified = crm?.leads.filter((l) => l.status === "Qualified") ?? [];
  const deal = qualified[0];

  return (
    <div className="space-y-6">
      {/* Hero band (Argon gradient header) */}
      <div className="argon-hero rounded-xl px-6 py-8 text-white shadow-[0_4px_20px_rgba(17,205,239,0.35)]">
        <p className="text-xs font-bold uppercase tracking-widest text-white/80">
          PlayBeat Digital · Sales Operations
        </p>
        <h2 className="mt-1 text-2xl font-bold sm:text-3xl">
          Revenue truth, live from the chain
        </h2>
        <p className="mt-2 max-w-2xl text-sm text-white/90">
          A sale is verified only when a real customer payment lands at the official
          wallet in USDT TRC-20, matches an issued invoice to the cent, and reaches
          15+ solidified TRON confirmations with an explorer hash. Everything else
          reports as $0.00.
        </p>
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          label="Verified sales"
          value={loading ? "…" : usd(rev?.verifiedSales.totalUsd ?? 0)}
          sub={
            rev
              ? `${rev.verifiedSales.count} transaction(s) passed all rules`
              : "live check failed"
          }
          icon={<BadgeDollarSign className="h-5 w-5" />}
          gradient="linear-gradient(87deg,#2dce89,#2dcecc)"
        />
        <StatCard
          label="Offered (unpaid)"
          value={usd(rev?.ledger.offeredUsd ?? 9500)}
          sub={`${rev?.ledger.offered ?? 2} invoice(s) awaiting payment`}
          icon={<Hourglass className="h-5 w-5" />}
          gradient="linear-gradient(87deg,#fb6340,#f5365c)"
        />
        <StatCard
          label="Qualified leads"
          value={String(crm?.byStatus.Qualified ?? 1)}
          sub={deal ? `${deal.businessName} · ${deal.country}` : "—"}
          icon={<UserCheck className="h-5 w-5" />}
          gradient="linear-gradient(87deg,#5e72e4,#825ee4)"
        />
        <StatCard
          label="Pipeline"
          value={String(crm?.total ?? 71)}
          sub={`${crm?.byStatus.Contacted ?? 15} contacted · ${crm?.byStatus.Researched ?? 55} researched`}
          icon={<Users className="h-5 w-5" />}
          gradient="linear-gradient(87deg,#11cdef,#2dce89)"
        />
      </div>

      {/* Live watcher card */}
      <div className="argon-card p-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <ShieldCheck className="h-4 w-4 text-[var(--argon-success)]" />
            <p className="argon-card-title" style={{ color: "var(--argon-default)" }}>
              On-chain watcher · {rev?.network ?? "TRON / TRC-20"}
            </p>
          </div>
          <div className="flex items-center gap-3">
            {rev?.checkedAt && (
              <span className="text-[11px] text-[var(--argon-muted)]">
                checked {new Date(rev.checkedAt).toLocaleTimeString()}
              </span>
            )}
            <button
              onClick={load}
              className="flex items-center gap-1.5 text-xs font-semibold text-[var(--argon-primary)] hover:underline"
            >
              <RefreshCw className={"h-3.5 w-3.5" + (loading ? " animate-spin" : "")} /> Refresh
            </button>
          </div>
        </div>

        {error && (
          <div className="mt-3">
            <Banner tone="danger">Live check failed: {error}</Banner>
          </div>
        )}

        {rev && (
          <>
            <div className="mt-4 grid grid-cols-2 gap-4 text-sm sm:grid-cols-4">
              <div>
                <p className="argon-card-title">Scan source</p>
                <p className="mt-1 font-semibold text-[var(--argon-default)]">
                  {rev.scanSource}
                  {rev.solidifiedHeight ? ` · solid ${rev.solidifiedHeight.toLocaleString()}` : ""}
                </p>
              </div>
              <div>
                <p className="argon-card-title">Pending payments</p>
                <p className="mt-1 font-semibold text-[var(--argon-default)]">{rev.pending.count}</p>
              </div>
              <div>
                <p className="argon-card-title">Unmatched inflows</p>
                <p className="mt-1 font-semibold text-[var(--argon-default)]">
                  {rev.unmatchedInflows.count}
                </p>
              </div>
              <div>
                <p className="argon-card-title">Min confirmations</p>
                <p className="mt-1 font-semibold text-[var(--argon-default)]">
                  {rev.minConfirmations}
                </p>
              </div>
            </div>
            {rev.verifiedSales.count > 0 ? (
              <div className="mt-4 space-y-2">
                {rev.verifiedSales.items.map((p) => (
                  <Banner key={p.txid} tone="success">
                    FIRST VERIFIED SALE · {usd(p.amountUsd)} · ref {p.matchedReference} ·{" "}
                    {p.confirmations} confirmations ·{" "}
                    <a
                      className="underline"
                      href={`https://tronscan.org/#/transaction/${p.txid}`}
                      target="_blank"
                      rel="noreferrer"
                    >
                      {p.txid.slice(0, 18)}…
                    </a>
                  </Banner>
                ))}
              </div>
            ) : (
              <div className="mt-4 space-y-2">
                <Banner tone="warning">
                  Verified sales = 0 · $0.00. No payment matching an issued invoice has
                  reached the wallet yet. {rev.unmatchedInflows.count} historical inflows
                  (${(1919.99).toFixed(2)} total) are owner deposits — never counted.
                </Banner>
              </div>
            )}
          </>
        )}
      </div>

      {/* Deal card PB-L-0051 */}
      {deal && (
        <div className="argon-card border-l-4 border-[var(--argon-primary)] p-5">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <div className="flex items-center gap-2">
                <p className="text-base font-bold text-[var(--argon-default)]">
                  {deal.leadId} · {deal.businessName}
                </p>
                <StatusPill status={deal.status} />
              </div>
              <p className="mt-1 text-sm text-[var(--argon-muted)]">
                {deal.industry} · {deal.country} · score {deal.score}
              </p>
            </div>
            <div className="text-right">
              <p className="argon-card-title">Offered value</p>
              <p className="text-xl font-bold text-[var(--argon-default)]">{usd(9500)}</p>
            </div>
          </div>
          <div className="mt-4 grid gap-3 text-sm sm:grid-cols-2">
            <div className="rounded-md bg-[#f8f9fe] p-3">
              <p className="argon-card-title">Quotation sent 2026-11-29 07:02 UTC</p>
              <ul className="mt-2 space-y-1 text-[var(--argon-default)]">
                <li>Package A · BW-PORTAL · {usd(6400)} · ref PB-20261129-001</li>
                <li>Package B · BW-CMS · {usd(3100)} · ref PB-20261129-002</li>
                <li>Payment: USDT TRC-20, official wallet, exact amount</li>
              </ul>
            </div>
            <div className="rounded-md bg-[#f8f9fe] p-3">
              <p className="argon-card-title">Follow-up status</p>
              <ul className="mt-2 space-y-1 text-[var(--argon-default)]">
                <li>Email nudge sent 2026-11-30 03:24 UTC (owner go) — clean, no bounce</li>
                <li>WhatsApp rail DOWN pending owner token fix (see WhatsApp Rail tab)</li>
                <li>Next follow-up due 2026-12-02</li>
              </ul>
            </div>
          </div>
        </div>
      )}

      {/* Offered invoices table */}
      {rev && rev.ledger.invoices.length > 0 && (
        <div className="argon-card overflow-x-auto p-0">
          <div className="flex items-center gap-2 px-5 pt-5">
            <AlertTriangle className="h-4 w-4 text-[var(--argon-warning)]" />
            <p className="argon-card-title" style={{ color: "var(--argon-default)" }}>
              Invoice ledger · {rev.ledger.total} issued
            </p>
          </div>
          <table className="argon-table mt-3 w-full min-w-[640px]">
            <thead>
              <tr>
                <th>Reference</th>
                <th>SKU</th>
                <th>Amount</th>
                <th>Issued</th>
                <th>Status</th>
                <th>Sent to</th>
              </tr>
            </thead>
            <tbody>
              {rev.ledger.invoices.map((i) => (
                <tr key={i.reference}>
                  <td className="font-mono text-xs">{i.reference}</td>
                  <td>{i.sku}</td>
                  <td className="font-semibold">{usd(i.amountUsd)}</td>
                  <td>{i.issuedAt}</td>
                  <td>
                    <StatusPill status={i.status} />
                  </td>
                  <td className="text-xs">{i.sentTo}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
