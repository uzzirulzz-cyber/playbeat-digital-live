"use client";

// CRM Pipeline: searchable/filterable table of all leads, deal detail dialog.

import { useMemo, useState } from "react";
import { Search } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { StatusPill } from "./argon";
import { usd, type CrmData, type Lead } from "@/lib/sales-types";

const FILTERS = ["All", "Qualified", "Contacted", "Researched"] as const;

export function CrmSection({ crm }: { crm: CrmData | null }) {
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState<(typeof FILTERS)[number]>("All");
  const [selected, setSelected] = useState<Lead | null>(null);

  const leads = useMemo(() => {
    if (!crm) return [];
    const q = query.trim().toLowerCase();
    return crm.leads.filter((l) => {
      if (filter !== "All" && l.status !== filter) return false;
      if (!q) return true;
      return (
        l.leadId.toLowerCase().includes(q) ||
        l.businessName.toLowerCase().includes(q) ||
        l.industry.toLowerCase().includes(q) ||
        l.country.toLowerCase().includes(q) ||
        l.website.toLowerCase().includes(q)
      );
    });
  }, [crm, query, filter]);

  if (!crm) {
    return <p className="text-sm text-[var(--argon-muted)]">Loading CRM snapshot…</p>;
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap gap-2">
          {FILTERS.map((f) => (
            <button
              key={f}
              data-active={filter === f}
              onClick={() => setFilter(f)}
              className="argon-navpill"
            >
              {f}
              <span className="ml-2 opacity-70">
                {f === "All" ? crm.total : (crm.byStatus[f] ?? 0)}
              </span>
            </button>
          ))}
        </div>
        <div className="relative w-full max-w-xs">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--argon-muted)]" />
          <Input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search lead, company, industry…"
            className="pl-9"
            aria-label="Search leads"
          />
        </div>
      </div>

      <div className="argon-card max-h-[70vh] overflow-y-auto p-0 modernize-scroll">
        <table className="argon-table w-full min-w-[820px]">
          <thead className="sticky top-0 z-10 bg-white">
            <tr>
              <th>Lead</th>
              <th>Business</th>
              <th>Country</th>
              <th>Score</th>
              <th>Status</th>
              <th>EV</th>
              <th>Next follow-up</th>
            </tr>
          </thead>
          <tbody>
            {leads.map((l) => (
              <tr
                key={l.leadId}
                onClick={() => setSelected(l)}
                className={
                  "cursor-pointer" +
                  (l.status === "Qualified" ? " border-l-4 border-l-[var(--argon-primary)]" : "")
                }
              >
                <td className="font-mono text-xs">{l.leadId}</td>
                <td className="font-semibold">
                  {l.businessName}
                  <span className="block text-[11px] font-normal text-[var(--argon-muted)]">
                    {l.productOfInterest}
                  </span>
                </td>
                <td>{l.country}</td>
                <td>
                  <span className="font-semibold">{l.score}</span>
                </td>
                <td>
                  <StatusPill status={l.status} />
                </td>
                <td>{l.expectedValueUsd > 0 ? usd(l.expectedValueUsd) : "—"}</td>
                <td className="text-xs">{l.nextFollowUp || "—"}</td>
              </tr>
            ))}
            {leads.length === 0 && (
              <tr>
                <td colSpan={7} className="py-8 text-center text-[var(--argon-muted)]">
                  No leads match this filter.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
      <p className="text-xs text-[var(--argon-muted)]">
        Snapshot generated {new Date(crm.generatedAt).toLocaleString()} from
        playbeat-sales-crm.csv · pipeline EV {usd(crm.pipelineEvUsd)} at catalog list prices.
      </p>

      <Dialog open={!!selected} onOpenChange={(o) => !o && setSelected(null)}>
        <DialogContent className="max-w-lg">
          {selected && (
            <>
              <DialogHeader>
                <DialogTitle className="flex items-center gap-2">
                  {selected.leadId} · {selected.businessName}
                  <StatusPill status={selected.status} />
                </DialogTitle>
                <DialogDescription>
                  {selected.industry} · {selected.country} · {selected.website}
                </DialogDescription>
              </DialogHeader>
              <div className="space-y-3 text-sm">
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <p className="argon-card-title">Score</p>
                    <p className="font-semibold">{selected.score}/100</p>
                  </div>
                  <div>
                    <p className="argon-card-title">Expected value</p>
                    <p className="font-semibold">
                      {selected.expectedValueUsd > 0 ? usd(selected.expectedValueUsd) : "—"}
                    </p>
                  </div>
                  <div>
                    <p className="argon-card-title">Product of interest</p>
                    <p>{selected.productOfInterest || "—"}</p>
                  </div>
                  <div>
                    <p className="argon-card-title">Next follow-up</p>
                    <p>{selected.nextFollowUp || "—"}</p>
                  </div>
                </div>
                <div>
                  <p className="argon-card-title">Contact channel</p>
                  <p className="mt-1 break-words text-xs text-[var(--argon-default)]">
                    {selected.contactChannel || "—"}
                  </p>
                </div>
                <div>
                  <p className="argon-card-title">Notes (latest)</p>
                  <p className="mt-1 max-h-56 overflow-y-auto whitespace-pre-wrap rounded-md bg-[#f8f9fe] p-3 text-xs leading-relaxed text-[#172b4d] modernize-scroll">
                    {selected.notes || "—"}
                  </p>
                </div>
              </div>
            </>
          )}
        </DialogContent>
      </Dialog>
    </div>
  );
}
