// Shared types for the PlayBeat sales dashboard modules.

export interface Lead {
  leadId: string;
  businessName: string;
  industry: string;
  country: string;
  website: string;
  contactChannel: string;
  productOfInterest: string;
  score: number;
  status: string;
  lastContacted: string;
  nextFollowUp: string;
  expectedValueUsd: number;
  notes: string;
}

export interface CrmData {
  generatedAt: string;
  source: string;
  total: number;
  byStatus: Record<string, number>;
  expectedValueUsdByStatus: Record<string, number>;
  pipelineEvUsd: number;
  leads: Lead[];
}

export interface LedgerInvoice {
  reference: string;
  leadId: string;
  company: string;
  sku: string;
  tier: string;
  amountUsd: number;
  issuedAt: string;
  status: string;
  sentTo?: string;
  quotationMessageId?: string;
}

export interface RevenueData {
  checkedAt: string;
  wallet: string;
  contract: string;
  network: string;
  minConfirmations: number;
  solidifiedHeight: number | null;
  solidifiedSource: string;
  scanSource: string;
  scanError: string | null;
  ledger: {
    total: number;
    offered: number;
    offeredUsd: number;
    expectedUsd: number;
    invoices: LedgerInvoice[];
  };
  verifiedSales: {
    count: number;
    totalUsd: number;
    items: Array<{
      txid: string;
      amountUsd: number;
      from: string;
      confirmations: number | null;
      confNote: string;
      matchedReference: string | null;
      timestampUtc: string | null;
    }>;
  };
  pending: { count: number; items: any[] };
  unmatchedInflows: {
    count: number;
    note: string;
    items: Array<{ txid: string; amountUsd: number; confirmations: number | null }>;
  };
}

export interface OutreachData {
  generatedAt: string;
  dailyCap: string;
  outboundToday: { date: string; count: number; items: string[] };
  logs: Array<{
    file: string;
    sections: Array<{
      title: string;
      rows: string[][];
      paragraphs: string[];
    }>;
  }>;
}

export interface VerifyResult {
  txid: string;
  explorerUrl: string;
  verdict: string;
  ok: boolean;
  rules: Array<{ rule: string; ok: boolean | null; detail: string }>;
  checkedAt: string;
  error?: string;
}

export const usd = (n: number | null | undefined) =>
  n === null || n === undefined
    ? "—"
    : "$" + n.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

export const STATUS_COLORS: Record<string, string> = {
  Qualified: "var(--argon-success)",
  Contacted: "var(--argon-info)",
  Researched: "var(--argon-muted)",
};
