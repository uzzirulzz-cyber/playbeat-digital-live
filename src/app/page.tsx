"use client";

// PlayBeat Sales Command Console — Argon Dashboard design (user-selected).
// Modules: Overview (live revenue truth) · CRM Pipeline · Payments · USDT
// (verify console + ledger) · WhatsApp Rail (live worker proxy) · Outreach Log.
// Public snapshots need no login; the worker rail uses the Connect chip.

import { useEffect, useState } from "react";
import { ArgonShell, type SalesTab } from "@/components/sales/argon";
import { OverviewSection } from "@/components/sales/overview";
import { CrmSection } from "@/components/sales/crm";
import { PaymentsSection } from "@/components/sales/payments";
import { WhatsappSection } from "@/components/sales/whatsapp";
import { OutreachSection } from "@/components/sales/outreach";
import type { CrmData, OutreachData } from "@/lib/sales-types";

const META: Record<SalesTab, { title: string; subtitle: string }> = {
  overview: {
    title: "Sales Overview",
    subtitle: "Verified revenue, offered invoices and today's pipeline truth",
  },
  crm: {
    title: "CRM Pipeline",
    subtitle: "71 leads · scores, stages, follow-up dates — snapshot from playbeat-sales-crm.csv",
  },
  payments: {
    title: "Payments · USDT",
    subtitle: "Invoice ledger and on-chain verify console (TRON / TRC-20)",
  },
  whatsapp: {
    title: "WhatsApp Rail",
    subtitle: "Meta WhatsApp Cloud API status via playbeat.digital worker",
  },
  outreach: {
    title: "Outreach Log",
    subtitle: "Dispatches, replies and daily outbound counter (cap 40–60)",
  },
};

export default function SalesConsolePage() {
  const [tab, setTab] = useState<SalesTab>("overview");
  const [crm, setCrm] = useState<CrmData | null>(null);
  const [outreach, setOutreach] = useState<OutreachData | null>(null);

  useEffect(() => {
    fetch("/api/sales/crm", { cache: "no-store" })
      .then((r) => r.json())
      .then(setCrm)
      .catch(() => setCrm(null));
    fetch("/api/sales/outreach", { cache: "no-store" })
      .then((r) => r.json())
      .then(setOutreach)
      .catch(() => setOutreach(null));
  }, []);

  // The legacy storefront body theme (body.pb-theme) and the legacy dark :root
  // variables are replaced while the Argon console is mounted; restored on
  // unmount so the legacy routes keep their look.
  useEffect(() => {
    document.body.classList.remove("pb-theme");
    document.body.classList.add("argon-active");
    return () => {
      document.body.classList.remove("argon-active");
      document.body.classList.add("pb-theme");
    };
  }, []);

  return (
    <ArgonShell tab={tab} onNavigate={setTab} title={META[tab].title} subtitle={META[tab].subtitle}>
      {tab === "overview" && <OverviewSection crm={crm} />}
      {tab === "crm" && <CrmSection crm={crm} />}
      {tab === "payments" && <PaymentsSection />}
      {tab === "whatsapp" && <WhatsappSection />}
      {tab === "outreach" && <OutreachSection log={outreach} />}
    </ArgonShell>
  );
}
