// Shared on-chain + rail constants and helpers for the PlayBeat sales API routes.
// Truth rules mirrored from scripts/usdt_watch_1129.py — the verified-sale gate:
// official USDT TRC-20 contract only, exact amount match to the cent, >= 15 TRON
// confirmations, explorer hash as the only proof. Screenshots never count.

export const WALLET = "TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59";
export const USDT_CONTRACT = "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t";
export const MIN_CONF = 15;
export const WORKER_BASE = "https://playbeat.digital";

const UA =
  "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36";

export async function getJson<T = any>(url: string, token?: string): Promise<T> {
  const res = await fetch(url, {
    headers: {
      "User-Agent": UA,
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    cache: "no-store",
    signal: AbortSignal.timeout(30000),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status} for ${new URL(url).host}`);
  return (await res.json()) as T;
}

export interface Trc20Transfer {
  txid: string;
  from: string | null;
  to: string | null;
  token: string | null;
  contract: string | null;
  decimals: number | null;
  valueRaw: string;
  blockTimestamp: number | null;
  confirmedByFilter: boolean;
}

export async function scanTransfers(): Promise<{
  transfers: Trc20Transfer[];
  source: string;
}> {
  // TronGrid primary, Tronscan fallback — same as the watcher script.
  try {
    const d = await getJson<{
      data?: Array<Record<string, any>>;
    }>(
      `https://api.trongrid.io/v1/accounts/${WALLET}/transactions/trc20` +
        `?only_confirmed=true&only_to=true&limit=50&contract_address=${USDT_CONTRACT}`
    );
    const transfers: Trc20Transfer[] = (d.data ?? []).map((t) => ({
      txid: t.transaction_id,
      from: t.from,
      to: t.to,
      token: t.token_info?.symbol ?? null,
      contract: t.token_info?.address ?? null,
      decimals: t.token_info?.decimals ?? null,
      valueRaw: String(t.value),
      blockTimestamp: t.block_timestamp ?? null,
      confirmedByFilter: true,
    }));
    return { transfers, source: "trongrid" };
  } catch {
    /* fall through to Tronscan */
  }
  const d = await getJson<{ token_transfers?: Array<Record<string, any>> }>(
    `https://apilist.tronscanapi.com/api/token_trc20/transfers` +
      `?relatedAddress=${WALLET}&contract_address=${USDT_CONTRACT}&limit=50&start=0`
  );
  const transfers: Trc20Transfer[] = (d.token_transfers ?? []).map((t) => ({
    txid: t.transaction_id,
    from: t.from_address,
    to: t.to_address,
    token: t.tokenInfo?.symbol ?? null,
    contract: t.tokenInfo?.contract_address ?? null,
    decimals: t.tokenInfo?.decimals ?? null,
    valueRaw: String(t.quant),
    blockTimestamp: t.block_ts ? Date.parse(t.block_ts) : null,
    confirmedByFilter: true,
  }));
  return { transfers, source: "tronscan" };
}

export async function solidifiedHeight(): Promise<{
  height: number | null;
  source: string;
}> {
  try {
    const d = await getJson<any>("https://api.trongrid.io/wallet/solidity/now");
    const n = d?.blockHeader?.number;
    if (n) return { height: n, source: "trongrid-solidity" };
  } catch {}
  try {
    const d = await getJson<any>("https://api.trongrid.io/wallet/getnowblock");
    const n = d?.blockHeader?.number;
    if (n) return { height: Math.max(0, n - 30), source: "trongrid-head-minus-30 (conservative)" };
  } catch {}
  try {
    const d = await getJson<any>("https://apilist.tronscanapi.com/api/system/status");
    const n = d?.solidityBlockNum ?? d?.latestBlockNum;
    if (n) return { height: Math.max(0, Number(n) - 30), source: "tronscan" };
  } catch {}
  return { height: null, source: "unavailable" };
}

export async function txBlock(txid: string): Promise<number | null> {
  try {
    const d = await getJson<any>(
      `https://api.trongrid.io/wallet/gettransactioninfobyid?value=${txid}`
    );
    return d?.blockNumber ?? null;
  } catch {
    return null;
  }
}

export function amountUsd(t: Trc20Transfer): number | null {
  try {
    return Math.round(Number(BigInt(t.valueRaw)) / 10 ** Number(t.decimals ?? 6) * 100) / 100;
  } catch {
    return null;
  }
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

export function matchInvoice(
  invoices: LedgerInvoice[],
  amt: number
): LedgerInvoice | null {
  return invoices.find((i) => Math.abs(i.amountUsd - amt) < 0.005) ?? null;
}

export function isoFromTs(ts: number | null): string | null {
  if (!ts) return null;
  return new Date(ts).toISOString();
}
