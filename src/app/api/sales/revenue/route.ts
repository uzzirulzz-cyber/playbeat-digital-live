import { NextResponse } from "next/server";
import fs from "fs";
import path from "path";
import ledgerSnapshot from "@/data/ledger.json";
import {
  WALLET,
  USDT_CONTRACT,
  MIN_CONF,
  scanTransfers,
  solidifiedHeight,
  txBlock,
  amountUsd,
  matchInvoice,
  isoFromTs,
  type LedgerInvoice,
  type Trc20Transfer,
} from "@/lib/sales-rail";

export const dynamic = "force-dynamic";

interface LedgerDoc {
  invoices: LedgerInvoice[];
}

// Prefer the live ledger file in this workspace; fall back to the bundled snapshot
// (deployments outside the workspace use the build-time snapshot).
function loadLedger(): LedgerDoc {
  try {
    const file = path.join(
      process.cwd(),
      "download",
      "usdt-invoice-ledger.json"
    );
    if (fs.existsSync(file)) {
      return JSON.parse(fs.readFileSync(file, "utf8")) as LedgerDoc;
    }
  } catch {}
  return { invoices: (ledgerSnapshot as any).invoices as LedgerInvoice[] };
}

export async function GET() {
  const checkedAt = new Date().toISOString();
  const ledger = loadLedger();
  let transfers: Trc20Transfer[] = [];
  let scanSource = "unavailable";
  let scanError: string | null = null;
  try {
    const r = await scanTransfers();
    transfers = r.transfers;
    scanSource = r.source;
  } catch (e: any) {
    scanError = e?.message ?? "scan failed";
  }
  const solid = await solidifiedHeight();

  const paid: any[] = [];
  const pending: any[] = [];
  const unmatched: any[] = [];

  for (const t of transfers) {
    if (t.to !== WALLET || t.contract !== USDT_CONTRACT) continue;
    const amt = amountUsd(t);
    if (amt === null) continue;
    let conf: number | null = null;
    let confNote = "";
    if (solid.height !== null) {
      const blk = await txBlock(t.txid);
      if (blk) conf = Math.max(0, solid.height - blk);
    }
    if (conf === null && t.confirmedByFilter) {
      conf = MIN_CONF;
      confNote = "solidified per TronGrid confirmed filter (>= policy minimum)";
    }
    const inv = matchInvoice(ledger.invoices, amt);
    const entry = {
      txid: t.txid,
      amountUsd: amt,
      from: t.from,
      confirmations: conf,
      confNote,
      matchedReference: inv ? inv.reference : null,
      timestampUtc: isoFromTs(t.blockTimestamp),
    };
    if (!inv) unmatched.push(entry);
    else if (conf !== null && conf >= MIN_CONF) paid.push(entry);
    else pending.push(entry);
  }

  const verifiedUsd = paid.reduce((s, p) => s + p.amountUsd, 0);
  const offered = ledger.invoices.filter((i) => i.status === "offered");
  const expectedUsd = ledger.invoices.reduce((s, i) => s + i.amountUsd, 0);

  return NextResponse.json({
    checkedAt,
    wallet: WALLET,
    contract: USDT_CONTRACT,
    network: "TRON / TRC-20",
    minConfirmations: MIN_CONF,
    solidifiedHeight: solid.height,
    solidifiedSource: solid.source,
    scanSource,
    scanError,
    ledger: {
      total: ledger.invoices.length,
      offered: offered.length,
      offeredUsd: Math.round(offered.reduce((s, i) => s + i.amountUsd, 0) * 100) / 100,
      expectedUsd: Math.round(expectedUsd * 100) / 100,
      invoices: ledger.invoices,
    },
    verifiedSales: { count: paid.length, totalUsd: Math.round(verifiedUsd * 100) / 100, items: paid },
    pending: { count: pending.length, items: pending },
    unmatchedInflows: {
      count: unmatched.length,
      note: "Not PlayBeat sales - no issued invoice matches (owner's own deposits). Never counted as revenue.",
      items: unmatched.slice(0, 12),
    },
  });
}
