import { NextResponse } from "next/server";
import {
  WALLET,
  USDT_CONTRACT,
  MIN_CONF,
  solidifiedHeight,
  txBlock,
  scanTransfers,
  amountUsd,
  matchInvoice,
  type Trc20Transfer,
} from "@/lib/sales-rail";
import ledgerSnapshot from "@/data/ledger.json";

export const dynamic = "force-dynamic";

// Deep-check a single transaction against the verified-sale rules:
// official contract, recipient = official wallet, exact amount vs an issued
// invoice, >= 15 solidified confirmations. Returns a rule-by-rule verdict.
export async function POST(req: Request) {
  let body: { txid?: string };
  try {
    body = await req.json();
  } catch {
    return NextResponse.json({ error: "Invalid JSON body." }, { status: 400 });
  }
  const txid = (body.txid ?? "").trim();
  if (!/^[0-9a-fA-F]{64}$/.test(txid)) {
    return NextResponse.json(
      { error: "txid must be a 64-character TRON transaction hash." },
      { status: 400 }
    );
  }

  const rules: Array<{ rule: string; ok: boolean | null; detail: string }> = [];
  const solid = await solidifiedHeight();
  const blk = await txBlock(txid);
  const conf = solid.height !== null && blk ? Math.max(0, solid.height - blk) : null;

  rules.push({
    rule: "Transaction exists on TRON mainnet",
    ok: blk !== null,
    detail: blk !== null ? `Block ${blk}` : "No block info returned by TronGrid (wrong hash or not yet included).",
  });
  rules.push({
    rule: `>= ${MIN_CONF} solidified confirmations`,
    ok: conf !== null ? conf >= MIN_CONF : null,
    detail: conf !== null
      ? `${conf} confirmations (solidified height ${solid.height}, source ${solid.source})`
      : `Solidified height unavailable (${solid.source}) - cannot compute confirmations.`,
  });

  // Find the tx among recent confirmed USDT transfers to the official wallet.
  let transfer: Trc20Transfer | null = null;
  let scanError: string | null = null;
  try {
    const { transfers } = await scanTransfers();
    transfer = transfers.find((t) => t.txid.toLowerCase() === txid.toLowerCase()) ?? null;
  } catch (e: any) {
    scanError = e?.message ?? "scan failed";
  }

  if (transfer) {
    const contractOk = transfer.contract === USDT_CONTRACT;
    const walletOk = transfer.to === WALLET;
    const amt = amountUsd(transfer);
    rules.push({
      rule: "Token contract is official USDT TRC-20",
      ok: contractOk,
      detail: contractOk ? USDT_CONTRACT : `Unexpected contract ${transfer.contract}`,
    });
    rules.push({
      rule: "Recipient is the official PlayBeat wallet",
      ok: walletOk,
      detail: walletOk ? WALLET : `Unexpected recipient ${transfer.to}`,
    });
    const invoices = ((ledgerSnapshot as any).invoices ?? []) as any[];
    // Prefer live ledger file when available (same as revenue route).
    let liveInvoices: any[] | null = null;
    try {
      const fs = await import("fs");
      const file = (await import("path")).join(
        process.cwd(),
        "download",
        "usdt-invoice-ledger.json"
      );
      if (fs.existsSync(file)) {
        liveInvoices = JSON.parse(fs.readFileSync(file, "utf8")).invoices;
      }
    } catch {}
    const inv = matchInvoice(liveInvoices ?? invoices, amt ?? -1);
    rules.push({
      rule: "Exact amount matches an issued invoice (to the cent)",
      ok: !!inv,
      detail: inv
        ? `${amt?.toFixed(2)} USD -> ${inv.reference} (${inv.sku}, ${inv.status})`
        : `${amt?.toFixed(2) ?? "?"} USD matches no issued invoice - unmatched inflows are never counted as revenue.`,
    });
    rules.push({
      rule: "Invoice status still collectible (offered/accepted)",
      ok: inv ? ["offered", "accepted"].includes(inv.status) : null,
      detail: inv ? `Invoice status: ${inv.status}` : "n/a",
    });
  } else {
    rules.push({
      rule: "Transfer found in recent wallet inflows",
      ok: false,
      detail: scanError
        ? `On-chain scan failed (${scanError}) - verify hash on tronscan.org.`
        : "Tx not among the last 50 confirmed USDT TRC-20 transfers to the official wallet. Wrong hash, wrong token, wrong recipient, or older than the scan window.",
    });
  }

  const ok = rules.every((r) => r.ok === true);
  return NextResponse.json({
    txid,
    explorerUrl: `https://tronscan.org/#/transaction/${txid}`,
    verdict: ok ? "VERIFIED SALE" : "NOT A VERIFIED SALE",
    ok,
    rules,
    checkedAt: new Date().toISOString(),
  });
}
