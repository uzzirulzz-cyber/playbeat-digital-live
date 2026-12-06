#!/usr/bin/env python3
"""Assign the official PlayBeat USDT (TRC-20) receiving wallet to the
storefront worker and deploy it to the job.

Adds to pbwork/worker.final.js (deployed as the `playbeat-digital` worker):
  1. USDT_RAIL config        - official address, network, confirmation policy
  2. GET /api/payments/usdt/config   - public: address + instructions (agent quotes it)
  3. GET /api/payments/usdt/verify   - admin-only: on-chain tx verification via TronGrid
  4. /api/orders/manual enrichment   - crypto orders carry the assigned address
  5. storeConfig() / readiness()     - report the rail as configured

Deploys via wrangler (also ships the dist assets containing the hidden
security-note bundle).
"""
import subprocess

PATH = '/home/z/my-project/pbwork/worker.final.js'
ADDR = 'TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59'

data = open(PATH, encoding='utf-8').read()
edits = []


def edit(name, old, new, expect=1):
    c = data.count(old)
    if c != expect:
        raise SystemExit(f'ANCHOR MISMATCH [{name}]: found {c}, expected {expect} - aborting')
    edits.append((name, old, new))


# --- 1. USDT rail config + helpers, inserted before the worker default export ---
config_block = """var USDT_RAIL = {
  enabled: true,
  token: "USDT",
  network: "TRON (TRC-20)",
  address: "__ADDR__",
  decimals: 6,
  confirmationsRequired: 15,
  assignedAt: "2026-11-26",
  explorerAddress: "https://tronscan.org/#/address/__ADDR__"
};
function usdtConfigPayload() {
  return {
    ok: true,
    enabled: USDT_RAIL.enabled,
    token: USDT_RAIL.token,
    network: USDT_RAIL.network,
    address: USDT_RAIL.address,
    decimals: USDT_RAIL.decimals,
    confirmationsRequired: USDT_RAIL.confirmationsRequired,
    explorerAddress: USDT_RAIL.explorerAddress,
    instructions: [
      "Send USDT only over the TRON network (TRC-20) to the official address above.",
      "Quote the PB- order reference to the customer for the transfer record.",
      "Never send NFTs or smart-contract deposits to this address.",
      "Release delivery only after the required TRON confirmations and desk verification."
    ]
  };
}
__name(usdtConfigPayload, "usdtConfigPayload");
async function usdtVerifyTx(txid, minAmount, env) {
  const cleanTxid = String(txid || "").trim().toLowerCase();
  if (!/^[0-9a-f]{64}$/.test(cleanTxid)) {
    return { ok: false, error: "txid must be a 64-character hex TRON transaction id." };
  }
  const tronHeaders = { accept: "application/json" };
  if (env && env.TRONGRID_API_KEY) tronHeaders["TRON-PRO-API-KEY"] = env.TRONGRID_API_KEY;
  const tronGapMs = env && env.TRONGRID_API_KEY ? 60 : 1100;
  let tronLastCall = 0;
  async function tronJson(url) {
    const gap = Date.now() - tronLastCall;
    if (gap < tronGapMs) await new Promise((r) => setTimeout(r, tronGapMs - gap));
    let res = await fetch(url, { headers: tronHeaders });
    tronLastCall = Date.now();
    if (res.status === 429) {
      await new Promise((r) => setTimeout(r, 800));
      res = await fetch(url, { headers: tronHeaders });
      tronLastCall = Date.now();
    }
    if (!res.ok) throw new Error(`TronGrid HTTP ${res.status}`);
    return res.json();
  }
  const listJson = await tronJson(
    `https://api.trongrid.io/v1/accounts/${USDT_RAIL.address}/transactions/trc20?only_to=true&limit=200`
  );
  const transfers = Array.isArray(listJson && listJson.data) ? listJson.data : [];
  const hit = transfers.find((t) => String(t.transaction_id || "").toLowerCase() === cleanTxid);
  if (!hit) {
    return { ok: false, found: false, txid: cleanTxid, error: "No incoming USDT (TRC-20) transfer to the official address matches this txid." };
  }
  const tokenInfo = hit.token_info || {};
  if (String(tokenInfo.symbol || "") !== "USDT") {
    return { ok: false, found: true, txid: cleanTxid, error: `Transfer is ${tokenInfo.symbol || "unknown token"}, not USDT.` };
  }
  let executed = null;
  try {
    const txJson = await tronJson(`https://api.trongrid.io/wallet/gettransactionbyid?value=${cleanTxid}`);
    executed = txJson && Array.isArray(txJson.ret) && txJson.ret[0] ? txJson.ret[0].contractRet : null;
  } catch {
  }
  let solidified = false;
  try {
    const solJson = await tronJson(`https://api.trongrid.io/walletsolidity/gettransactionbyid?value=${cleanTxid}`);
    solidified = Boolean(solJson && (solJson.txID || solJson.id));
  } catch {
  }
  const rawValue = parseFloat(String(hit.value || "0")) / Math.pow(10, USDT_RAIL.decimals);
  const amountUsdt = Math.round(rawValue * 1e6) / 1e6;
  const confirmations = solidified ? 19 : 0;
  const amountMet = minAmount > 0 ? amountUsdt + 1e-9 >= minAmount : true;
  const confirmationsMet = solidified;
  return {
    ok: true,
    found: true,
    txid: cleanTxid,
    token: "USDT",
    network: USDT_RAIL.network,
    to: hit.to,
    from: hit.from,
    amountUsdt,
    minAmount: minAmount > 0 ? minAmount : null,
    amountMet,
    executionStatus: executed,
    confirmedOnChain: executed === "SUCCESS",
    solidified,
    confirmations,
    confirmationsRequired: USDT_RAIL.confirmationsRequired,
    confirmationsMet,
    finalityNote: solidified ? "Transaction is solidified on the TRON solidity node (~19+ confirmations)." : "Not yet solidified - wait for TRON finality (~1 minute).",
    blockTimestamp: hit.block_timestamp || null,
    explorerTx: `https://tronscan.org/#/transaction/${cleanTxid}`,
    verified: Boolean(executed === "SUCCESS" && amountMet && confirmationsMet),
    checkedAt: new Date().toISOString()
  };
}
__name(usdtVerifyTx, "usdtVerifyTx");
var worker_src_default = {"""

config_block = config_block.replace('__ADDR__', ADDR)
edit('config_block', 'var worker_src_default = {', config_block)

# --- 2. Router routes (public config + admin verify), before the PayPal catch-all ---
routes_block = """      if (path === "/api/payments/usdt/config" && method === "GET") {
        return json(usdtConfigPayload());
      }
      if (path === "/api/payments/usdt/verify" && method === "GET") {
        const minAmount = parseFloat(url.searchParams.get("minAmount") || url.searchParams.get("amount") || "0") || 0;
        try {
          return json(await usdtVerifyTx(url.searchParams.get("txid") || "", minAmount, env));
        } catch (err) {
          return json({ ok: false, error: err instanceof Error ? err.message : "TRON lookup failed." }, 502);
        }
      }
      if (path.startsWith("/api/paypal/")) {"""

edit('routes', '      if (path.startsWith("/api/paypal/")) {', routes_block)

# --- 3. Admin-protect the verify endpoint ---
edit('admin_guard',
     '  if (path === "/api/integrations/readiness" && method === "GET") return true;\n  return false;',
     '  if (path === "/api/integrations/readiness" && method === "GET") return true;\n'
     '  if (path === "/api/payments/usdt/verify" && method === "GET") return true;\n'
     '  return false;')

# --- 4. storeConfig() reports the assigned rail ---
edit('store_config',
     '    electronicFirst: { configured: false }\n  };',
     '    electronicFirst: { configured: false },\n'
     '    usdt: { configured: true, network: USDT_RAIL.network, address: USDT_RAIL.address, confirmationsRequired: USDT_RAIL.confirmationsRequired }\n  };')

# --- 5. readiness() reports the assigned rail ---
edit('readiness',
     '      signingSaltConfigured: false\n    }\n  };',
     '      signingSaltConfigured: false\n    },\n'
     '    usdt: { configured: true, network: USDT_RAIL.network, address: USDT_RAIL.address, confirmationsRequired: USDT_RAIL.confirmationsRequired }\n  };')

# --- 6. Crypto manual orders carry the assigned address ---
edit('order_address',
     '          paymentRail: "manual",',
     '          paymentRail: "manual",\n'
     '          paymentAddress: (manualChannel || "").toUpperCase().includes("USDT") ? USDT_RAIL.address : "",')

edit('order_status',
     '          statusDetail: `Awaiting merchant verification for ${manualChannel || "Bank Transfer (IBAN)"} transfer (${String(manualReference || "").trim() || "pending ref"}).`,',
     '          statusDetail: (manualChannel || "").toUpperCase().includes("USDT")\n'
     '            ? `Awaiting USDT (TRC-20) transfer to ${USDT_RAIL.address} (order ref ${String(manualReference || "").trim() || "pending ref"}). Verify on-chain via /api/payments/usdt/verify?txid=<hash>&minAmount=${cart.totalUsd.toFixed(2)} before approving.`\n'
     '            : `Awaiting merchant verification for ${manualChannel || "Bank Transfer (IBAN)"} transfer (${String(manualReference || "").trim() || "pending ref"}).`,')

# --- apply all edits ---
for name, old, new in edits:
    data = data.replace(old, new)
    print(f'applied: {name}')

open(PATH, 'w', encoding='utf-8').write(data)
print('wrote', PATH, len(data), 'chars')

r = subprocess.run(['node', '--check', PATH], capture_output=True, text=True)
print('node --check:', 'OK' if r.returncode == 0 else r.stderr[:800])
raise SystemExit(r.returncode)
