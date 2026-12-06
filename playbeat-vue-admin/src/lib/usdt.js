// Live on-chain TRC-20 helpers for the verified-sale gate.
// Faithful browser port of the MoonShine panel's UsdtScanner + UsdtVerifier
// (which itself mirrors the worker's verified-sale rules):
//   official USDT TRC-20 contract only, recipient = official PlayBeat wallet,
//   exact amount match to an issued invoice (±$0.005), >= 15 solidified
//   confirmations, explorer hash as the only proof.
// Exact arithmetic uses BigInt (replaces PHP BCMath, round-half-up to cent).
import { snapshotInvoices } from './snapshot.js'

export const WALLET = 'TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59'
export const CONTRACT = 'TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t'
export const MIN_CONF = 15
export const EXPLORER_TX = 'https://tronscan.org/#/transaction/'
export const EXPLORER_WALLET = 'https://tronscan.org/#/address/'

const TRONGRID = 'https://api.trongrid.io'
const TRONSCAN = 'https://apilist.tronscanapi.com'
const SCAN_TTL_MS = 45 * 1000 // mirrors the 45s server cache in the PHP panel

async function jget(url, timeoutMs = 30000) {
  const ctrl = new AbortController()
  const timer = setTimeout(() => ctrl.abort(), timeoutMs)
  try {
    const res = await fetch(url, { signal: ctrl.signal, headers: { Accept: 'application/json' } })
    if (!res.ok) throw new Error('HTTP ' + res.status)
    return await res.json()
  } finally {
    clearTimeout(timer)
  }
}

let scanCache = { at: 0, data: null }

async function fetchTransfers() {
  // TronGrid primary (confirmed + to-wallet only) — same filters as the watcher.
  try {
    const d = await jget(
      `${TRONGRID}/v1/accounts/${WALLET}/transactions/trc20?only_confirmed=true&only_to=true&limit=50&contract_address=${CONTRACT}`
    )
    const transfers = (d.data || []).map((t) => ({
      txid: String(t.transaction_id || ''),
      from: t.from || null,
      to: t.to || null,
      token: t.token_info?.symbol || null,
      contract: t.token_info?.address || null,
      decimals: t.token_info?.decimals != null ? parseInt(t.token_info.decimals, 10) : null,
      valueRaw: String(t.value || '0'),
      blockTimestamp: t.block_timestamp ?? null,
    }))
    return { transfers, source: 'trongrid' }
  } catch {
    // fall through to Tronscan
  }
  // Tronscan fallback — same endpoint as the watcher script.
  const d = await jget(
    `${TRONSCAN}/api/token_trc20/transfers?relatedAddress=${WALLET}&contract_address=${CONTRACT}&limit=50&start=0`
  )
  const transfers = (d.token_transfers || []).map((t) => ({
    txid: String(t.transaction_id || ''),
    from: t.from_address || null,
    to: t.to_address || null,
    token: t.tokenInfo?.symbol || null,
    contract: t.tokenInfo?.contract_address || null,
    decimals: t.tokenInfo?.decimals != null ? parseInt(t.tokenInfo.decimals, 10) : null,
    valueRaw: String(t.quant || '0'),
    blockTimestamp: t.block_ts ? Date.parse(t.block_ts) : null,
  }))
  return { transfers, source: 'tronscan' }
}

export async function scanTransfers() {
  const now = Date.now()
  if (scanCache.data && now - scanCache.at < SCAN_TTL_MS) return scanCache.data
  const data = await fetchTransfers()
  scanCache = { at: now, data }
  return data
}

export function clearScanCache() {
  scanCache = { at: 0, data: null }
}

// Latest solidified block height with conservative fallbacks.
// Field shapes verified against the live APIs:
//   trongrid /walletsolidity/getnowblock -> block_header.raw_data.number (solidified)
//   trongrid /wallet/getnowblock         -> block_header.raw_data.number (head)
//   tronscan /api/system/status          -> solidity.block (solidified)
export async function solidifiedHeight() {
  try {
    const d = await jget(`${TRONGRID}/walletsolidity/getnowblock`)
    const n = d?.block_header?.raw_data?.number ?? d?.blockHeader?.number
    if (n) return { height: parseInt(n, 10), source: 'trongrid-solidity' }
  } catch {
    /* try next */
  }
  try {
    const d = await jget(`${TRONGRID}/wallet/getnowblock`)
    const n = d?.block_header?.raw_data?.number ?? d?.blockHeader?.number
    if (n) return { height: Math.max(0, parseInt(n, 10) - 30), source: 'trongrid-head-minus-30 (conservative)' }
  } catch {
    /* try next */
  }
  try {
    const d = await jget(`${TRONSCAN}/api/system/status`)
    const n = d?.solidity?.block ?? d?.database?.confirmedBlock ?? d?.solidityBlockNum ?? d?.latestBlockNum
    if (n) return { height: Math.max(0, parseInt(n, 10) - 30), source: 'tronscan' }
  } catch {
    /* give up */
  }
  return { height: null, source: 'unavailable' }
}

export async function txBlock(txid) {
  try {
    const d = await jget(`${TRONGRID}/wallet/gettransactioninfobyid?value=${encodeURIComponent(txid)}`)
    return d?.blockNumber != null ? parseInt(d.blockNumber, 10) : null
  } catch {
    return null
  }
}

export function confOf(txid, solidHeight, blk) {
  if (solidHeight == null || blk == null) return null
  return Math.max(0, solidHeight - blk)
}

// Exact USD amount from a raw TRC-20 value. BigInt port of the BCMath logic:
// usd6 = floor(raw / 10^decimals) at 6 dp; cents = floor(usd6*100 + 0.5)/100.
export function amountUsd(t) {
  const raw = String(t?.valueRaw ?? '')
  if (!/^\d+$/.test(raw)) return null
  const decimals = BigInt(t?.decimals ?? 6)
  const base = 10n ** decimals
  const whole = BigInt(raw) / base
  const frac = BigInt(raw) % base
  const frac6 = (frac * 1000000n) / base // floor at 6 dp — matches bcdiv
  const usd6Micros = whole * 1000000n + frac6 // value in 1e-6 USD
  const cents = (usd6Micros + 5000n) / 10000n // round-half-up to the cent
  const s = cents.toString().padStart(3, '0')
  return s.slice(0, -2) + '.' + s.slice(-2)
}

// Exact-to-the-cent match against the invoices list (±$0.005 window).
export function matchInvoice(amountUsdStr, invoices = snapshotInvoices) {
  const amt = parseFloat(amountUsdStr)
  if (!Number.isFinite(amt)) return null
  return invoices.find((inv) => Math.abs(parseFloat(inv.amount_usd) - amt) < 0.005) || null
}

const OPEN_STATUSES = ['offered', 'accepted']

function invalidInput(txid) {
  return {
    txid,
    explorerUrl: '',
    verdict: 'INVALID INPUT',
    ok: false,
    rules: [
      {
        rule: 'Input format',
        ok: false,
        detail: 'txid must be a 64-character TRON transaction hash.',
      },
    ],
    checkedAt: new Date().toISOString(),
  }
}

// Rule-by-rule verified-sale verdict for a single txid. A sale counts ONLY if
// every rule passes. This console is advisory; the worker's
// POST /api/payments/usdt/verify stays the official go signal.
export async function verify(rawTxid, invoices = snapshotInvoices) {
  const txid = String(rawTxid || '').trim()
  if (!/^[0-9a-fA-F]{64}$/.test(txid)) return invalidInput(txid)

  const rules = []
  const solid = await solidifiedHeight()
  const blk = await txBlock(txid)
  const conf = confOf(txid, solid.height, blk)

  rules.push({
    rule: 'Transaction exists on TRON mainnet',
    ok: blk !== null,
    detail:
      blk !== null
        ? 'Block ' + blk
        : 'No block info returned by TronGrid (wrong hash or not yet included).',
  })
  rules.push({
    rule: '>= ' + MIN_CONF + ' solidified confirmations',
    ok: conf !== null ? conf >= MIN_CONF : null,
    detail:
      conf !== null
        ? conf + ' confirmations (solidified height ' + solid.height + ', source ' + solid.source + ')'
        : 'Solidified height unavailable (' + solid.source + ') — cannot compute confirmations.',
  })

  let transfer = null
  let scanError = null
  try {
    const scan = await scanTransfers()
    transfer = scan.transfers.find((t) => t.txid.toLowerCase() === txid.toLowerCase()) || null
  } catch (e) {
    scanError = e?.message || String(e)
  }

  if (transfer !== null) {
    const contractOk = (transfer.contract || null) === CONTRACT
    const walletOk = (transfer.to || null) === WALLET
    const amt = amountUsd(transfer)

    rules.push({
      rule: 'Token contract is official USDT TRC-20',
      ok: contractOk,
      detail: contractOk ? CONTRACT : 'Unexpected contract ' + (transfer.contract || 'n/a'),
    })
    rules.push({
      rule: 'Recipient is the official PlayBeat wallet',
      ok: walletOk,
      detail: walletOk ? WALLET : 'Unexpected recipient ' + (transfer.to || 'n/a'),
    })
    const inv = amt !== null ? matchInvoice(amt, invoices) : null
    rules.push({
      rule: 'Exact amount matches an issued invoice (to the cent)',
      ok: inv !== null,
      detail:
        inv !== null
          ? (amt || '?') + ' USD -> ' + inv.reference + ' (' + inv.sku + ', ' + inv.status + ')'
          : (amt || '?') + ' USD matches no issued invoice — unmatched inflows are never counted as revenue.',
    })
    rules.push({
      rule: 'Invoice status still collectible (offered/accepted)',
      ok: inv !== null ? OPEN_STATUSES.includes(inv.status) : null,
      detail: inv !== null ? 'Invoice status: ' + inv.status : 'n/a',
    })
  } else {
    rules.push({
      rule: 'Transfer found in recent wallet inflows',
      ok: false,
      detail:
        scanError !== null
          ? 'On-chain scan failed (' + scanError + ') — verify hash on tronscan.org.'
          : 'Tx not among the last 50 confirmed USDT TRC-20 transfers to the official wallet. Wrong hash, wrong token, wrong recipient, or older than the scan window.',
    })
  }

  const ok = rules.every((r) => r.ok === true)
  return {
    txid,
    explorerUrl: EXPLORER_TX + txid,
    verdict: ok ? 'VERIFIED SALE' : 'NOT A VERIFIED SALE',
    ok,
    rules,
    checkedAt: new Date().toISOString(),
  }
}

function addUsd(aCents, usdStr) {
  return aCents + BigInt((Math.round(parseFloat(usdStr) * 100)).toString())
}

function centsToUsdStr(cents) {
  const s = cents.toString().padStart(3, '0')
  return s.slice(0, -2) + '.' + s.slice(-2)
}

// Live revenue truth: transfers matching issued invoices with MIN_CONF
// confirmations. Everything else stays $0.00 — unmatched inflows are the
// owner's own deposits and are NEVER counted as revenue.
export async function revenueTruth(invoices = snapshotInvoices) {
  const scan = await scanTransfers()
  const solid = await solidifiedHeight()

  let verifiedCount = 0
  let verifiedCents = 0n
  let pendingCount = 0
  let pendingCents = 0n
  let unmatched = 0
  const inflows = []

  for (const t of scan.transfers) {
    if ((t.contract || null) !== CONTRACT) continue
    const amt = amountUsd(t)
    if (amt === null) continue
    const inv = matchInvoice(amt, invoices)
    const blk = await txBlock(t.txid)
    const conf = confOf(t.txid, solid.height, blk)
    const collectible = inv !== null && OPEN_STATUSES.includes(inv.status)
    if (collectible && conf !== null && conf >= MIN_CONF) {
      verifiedCount++
      verifiedCents = addUsd(verifiedCents, amt)
    } else if (collectible) {
      pendingCount++
      pendingCents = addUsd(pendingCents, amt)
    } else {
      unmatched++
    }
    inflows.push({ ...t, amountUsd: amt, invoice: inv, conf })
  }

  return {
    verifiedCount,
    verifiedUsd: centsToUsdStr(verifiedCents),
    pendingCount,
    pendingUsd: centsToUsdStr(pendingCents),
    unmatched,
    inflows,
    source: scan.source,
    solidifiedHeight: solid.height,
    solidifiedSource: solid.source,
  }
}
