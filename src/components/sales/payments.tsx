"use client";

// Payments · USDT: invoice ledger, on-chain verify console, rail constants.

import { useEffect, useState } from "react";
import { SearchCheck, ExternalLink, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Banner } from "./argon";
import { StatusPill } from "./argon";
import { usd, type RevenueData, type VerifyResult } from "@/lib/sales-types";

export function PaymentsSection() {
  const [rev, setRev] = useState<RevenueData | null>(null);
  const [txid, setTxid] = useState("");
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<VerifyResult | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch("/api/sales/revenue", { cache: "no-store" })
      .then((r) => r.json())
      .then(setRev)
      .catch(() => setRev(null));
  }, []);

  async function verify() {
    setBusy(true);
    setError("");
    setResult(null);
    try {
      const res = await fetch("/api/sales/usdt-verify", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ txid: txid.trim() }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data?.error || "Verify failed.");
      setResult(data);
    } catch (e: any) {
      setError(e?.message || "Verify failed.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-6">
      {/* Verify console */}
      <div className="argon-card p-5">
        <div className="flex items-center gap-2">
          <SearchCheck className="h-4 w-4 text-[var(--argon-primary)]" />
          <p className="argon-card-title" style={{ color: "var(--argon-default)" }}>
            On-chain verify console · deep-check a transaction hash
          </p>
        </div>
        <p className="mt-2 text-xs text-[var(--argon-muted)]">
          Rule-by-rule verdict against the verified-sale policy: official USDT TRC-20
          contract, official wallet recipient, exact invoice match, 15+ solidified
          confirmations, invoice still collectible. Explorer hash is the only accepted
          proof — screenshots never count.
        </p>
        <div className="mt-3 flex flex-col gap-2 sm:flex-row">
          <Input
            value={txid}
            onChange={(e) => setTxid(e.target.value)}
            placeholder="TRON transaction hash (64 hex chars)"
            className="font-mono text-xs"
            aria-label="Transaction hash"
          />
          <Button
            onClick={verify}
            disabled={busy || txid.trim().length !== 64}
            className="shrink-0 bg-[var(--argon-primary)] text-white hover:bg-[#465cd8]"
          >
            {busy ? <Loader2 className="h-4 w-4 animate-spin" /> : "Verify"}
          </Button>
        </div>
        {error && (
          <div className="mt-3">
            <Banner tone="danger">{error}</Banner>
          </div>
        )}
        {result && (
          <div className="mt-4 space-y-3">
            <Banner tone={result.ok ? "success" : "warning"}>
              <span className="font-bold">{result.verdict}</span> ·{" "}
              <a
                href={result.explorerUrl}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 underline"
              >
                tronscan <ExternalLink className="inline h-3 w-3" />
              </a>
            </Banner>
            <div className="overflow-hidden rounded-md border border-[#e9ecef]">
              {result.rules.map((r, i) => (
                <div
                  key={i}
                  className="flex items-start gap-3 border-b border-[#edf0f5] px-4 py-2.5 last:border-0"
                >
                  <span
                    className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full text-[11px] font-bold text-white"
                    style={{
                      background:
                        r.ok === true
                          ? "var(--argon-success)"
                          : r.ok === false
                            ? "var(--argon-danger)"
                            : "var(--argon-muted)",
                    }}
                  >
                    {r.ok === true ? "✓" : r.ok === false ? "✕" : "?"}
                  </span>
                  <div className="min-w-0">
                    <p className="text-sm font-semibold text-[var(--argon-default)]">{r.rule}</p>
                    <p className="text-xs text-[var(--argon-muted)]">{r.detail}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Rail constants */}
      {rev && (
        <div className="argon-card p-5">
          <p className="argon-card-title">Official rail constants</p>
          <div className="mt-3 grid gap-3 text-sm sm:grid-cols-2">
            <div className="rounded-md bg-[#f8f9fe] p-3">
              <p className="argon-card-title">Official wallet</p>
              <p className="mt-1 break-all font-mono text-xs">{rev.wallet}</p>
            </div>
            <div className="rounded-md bg-[#f8f9fe] p-3">
              <p className="argon-card-title">Official USDT contract</p>
              <p className="mt-1 break-all font-mono text-xs">{rev.contract}</p>
            </div>
            <div className="rounded-md bg-[#f8f9fe] p-3">
              <p className="argon-card-title">Network · policy</p>
              <p className="mt-1">
                TRON / TRC-20 only · {rev.minConfirmations}+ solidified confirmations ·
                SUCCESS status
              </p>
            </div>
            <div className="rounded-md bg-[#f8f9fe] p-3">
              <p className="argon-card-title">Explorer</p>
              <a
                className="mt-1 inline-flex items-center gap-1 text-[var(--argon-primary)] hover:underline"
                href={`https://tronscan.org/#/address/${rev.wallet}`}
                target="_blank"
                rel="noreferrer"
              >
                tronscan.org · wallet history <ExternalLink className="h-3 w-3" />
              </a>
            </div>
          </div>
          <p className="mt-3 text-xs text-[var(--argon-muted)]">
            Delivery starts only after the official go signal: playbeat.digital
            /api/payments/usdt/verify returns verified true on an admin session.
          </p>
        </div>
      )}

      {/* Ledger table (full detail) */}
      {rev && (
        <div className="argon-card overflow-x-auto p-0">
          <div className="px-5 pt-5">
            <p className="argon-card-title">
              Invoice ledger · {rev.ledger.total} issued · {rev.ledger.offered} offered ·{" "}
              {usd(rev.ledger.offeredUsd)} awaiting payment
            </p>
          </div>
          <table className="argon-table mt-3 w-full min-w-[760px]">
            <thead>
              <tr>
                <th>Reference</th>
                <th>Company</th>
                <th>SKU</th>
                <th>Tier</th>
                <th>Amount</th>
                <th>Issued</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {rev.ledger.invoices.map((i) => (
                <tr key={i.reference}>
                  <td className="font-mono text-xs">{i.reference}</td>
                  <td>{i.company}</td>
                  <td>{i.sku}</td>
                  <td>{i.tier}</td>
                  <td className="font-semibold">{usd(i.amountUsd)}</td>
                  <td>{i.issuedAt}</td>
                  <td>
                    <StatusPill status={i.status} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
