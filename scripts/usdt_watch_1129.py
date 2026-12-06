#!/usr/bin/env python3
"""USDT TRC-20 on-chain payment watcher — the 'verified sale' gate.

Truth rules (USDT Payment Policy):
- Only the explorer-side transaction record counts; screenshots never suffice.
- Official USDT TRC-20 contract on TRON mainnet only (TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t).
- Sale counted ONLY when: transfer to official wallet, contract OK, amount matches an
  issued invoice to the cent, tx SUCCESS, and confirmations >= 15 (TRON solidity).
- Official go signal remains playbeat.digital /api/payments/usdt/verify (admin session);
  this script reports the on-chain truth and flags admin verification needed.

Usage:
  python3 scripts/usdt_watch_1129.py            # full scan + invoice match
  python3 scripts/usdt_watch_1129.py <txid>     # deep-check one transaction
"""
import json
import ssl
import sys
import urllib.request
from datetime import datetime, timezone

WALLET = "TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59"
USDT_CONTRACT = "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t"
MIN_CONF = 15
LEDGER = "/home/z/my-project/download/usdt-invoice-ledger.json"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"}
CTX = ssl.create_default_context()


def get_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
        return json.load(r)


def solidified_height():
    try:
        d = get_json("https://api.trongrid.io/walletsolidity/getnowblock")
        h = d.get("block_header", {}).get("raw_data", {}).get("number")
        if h:
            return h, "trongrid-solidity"
    except Exception:
        pass
    try:
        d = get_json("https://api.trongrid.io/wallet/getnowblock")
        h = d.get("block_header", {}).get("raw_data", {}).get("number")
        if h:
            return max(0, h - 30), "trongrid-head-minus-30 (conservative)"
    except Exception:
        pass
    try:
        st = get_json("https://apilist.tronscanapi.com/api/system/status")
        h = st.get("solidityBlockNum") or st.get("latestBlockNum")
        if h:
            return max(0, int(h) - 30), "tronscan"
    except Exception:
        pass
    return None, "unavailable"


def tx_block(txid):
    try:
        info = get_json(f"https://api.trongrid.io/wallet/gettransactioninfobyid?value={txid}")
        return info.get("blockNumber")
    except Exception:
        return None


def scan_transfers():
    """TronGrid primary, Tronscan fallback. Returns list of transfer dicts."""
    out = []
    try:
        d = get_json(f"https://api.trongrid.io/v1/accounts/{WALLET}/transactions/trc20"
                     f"?only_confirmed=true&only_to=true&limit=50&contract_address={USDT_CONTRACT}")
        for t in d.get("data", []):
            out.append({
                "txid": t.get("transaction_id"),
                "from": t.get("from"),
                "to": t.get("to"),
                "token": t.get("token_info", {}).get("symbol"),
                "contract": t.get("token_info", {}).get("address"),
                "decimals": t.get("token_info", {}).get("decimals"),
                "valueRaw": t.get("value"),
                "blockTimestamp": t.get("block_timestamp"),
                "confirmedByFilter": True,
            })
        print(f"TronGrid: {len(out)} confirmed USDT transfers to wallet (last 50)")
        return out
    except Exception as e:
        print(f"TronGrid unavailable ({type(e).__name__}: {e}); trying Tronscan...")
    try:
        d = get_json(f"https://apilist.tronscanapi.com/api/token_trc20/transfers"
                     f"?relatedAddress={WALLET}&contract_address={USDT_CONTRACT}&limit=50&start=0")
        for t in d.get("token_transfers", []):
            out.append({
                "txid": t.get("transaction_id"),
                "from": t.get("from_address"),
                "to": t.get("to_address"),
                "token": t.get("tokenInfo", {}).get("symbol"),
                "contract": t.get("tokenInfo", {}).get("contract_address"),
                "decimals": t.get("tokenInfo", {}).get("decimals"),
                "valueRaw": str(t.get("quant")),
                "blockTimestamp": t.get("block_ts"),
            })
        print(f"Tronscan: {len(out)} confirmed USDT transfers to wallet (last 50)")
    except Exception as e:
        print(f"Tronscan also unavailable: {type(e).__name__}: {e}")
    return out


def ledger():
    try:
        return json.load(open(LEDGER, encoding="utf-8"))
    except Exception:
        return {"invoices": []}


def classify(transfers, solid, inv):
    paid, pending, unmatched = [], [], []
    for t in transfers:
        if t["to"] != WALLET or t["contract"] != USDT_CONTRACT:
            continue
        try:
            amt = round(int(t["valueRaw"]) / (10 ** int(t["decimals"] or 6)), 2)
        except Exception:
            continue
        conf = None
        conf_note = ""
        if solid:
            blk = tx_block(t["txid"])
            if blk:
                conf = max(0, solid - blk)
        if conf is None and t.get("confirmedByFilter"):
            conf = MIN_CONF
            conf_note = " (solidified per TronGrid confirmed filter, >= policy minimum)"
        match = next((i for i in inv["invoices"] if abs(i["amountUsd"] - amt) < 0.005), None)
        entry = {"txid": t["txid"], "amountUsd": amt, "from": t["from"],
                 "confirmations": conf, "confNote": conf_note,
                 "matchedReference": match["reference"] if match else None,
                 "timestampUtc": datetime.fromtimestamp(t["blockTimestamp"] / 1000, tz=timezone.utc).isoformat()
                 if t.get("blockTimestamp") else None}
        if match is None:
            unmatched.append(entry)
        elif conf is not None and conf >= MIN_CONF:
            paid.append(entry)
        else:
            pending.append(entry)
    return paid, pending, unmatched


def main():
    inv = ledger()
    print(f"Wallet: {WALLET}  |  contract: {USDT_CONTRACT}  |  min confirmations: {MIN_CONF}")
    print(f"Invoice ledger: {len(inv['invoices'])} invoice(s) issued, "
          f"total {sum(i['amountUsd'] for i in inv['invoices']):.2f} USD expected")
    if len(sys.argv) > 1:
        txid = sys.argv[1]
        solid, src = solidified_height()
        blk = tx_block(txid)
        conf = max(0, solid - blk) if (solid and blk) else None
        print(f"\nDEEP CHECK {txid}\n  block: {blk}  | solidified height: {solid} ({src})  | "
              f"confirmations: {conf if conf is not None else 'unknown'}  ->  "
              f"{'GO (>=15)' if conf is not None and conf >= MIN_CONF else 'NOT FINAL'}")
        return
    transfers = scan_transfers()
    solid, src = solidified_height()
    print(f"Solidified TRON height: {solid} ({src})")
    paid, pending, unmatched = classify(transfers, solid, inv)
    total_paid = sum(p["amountUsd"] for p in paid)
    print(f"\n== VERIFIED SALES (>= {MIN_CONF} confirmations AND matched to an issued invoice): "
          f"{len(paid)} ==  total USD {total_paid:.2f}")
    for p in paid:
        print(f"   {p['txid']}  {p['amountUsd']:.2f} USD  ref={p['matchedReference'] or 'UNMATCHED'}")
    print(f"== PENDING (matched invoice, < {MIN_CONF} confirmations): {len(pending)} ==")
    for p in pending:
        print(f"   {p['txid']}  {p['amountUsd']:.2f} USD  conf={p['confirmations']}  "
              f"ref={p['matchedReference'] or 'UNMATCHED'}")
    for p in paid:
        if p.get("confNote"):
            print(f"   note: {p['txid'][:20]}… {p['confNote']}")
    print(f"== UNMATCHED INFLOWS: {len(unmatched)} ==  NOT PlayBeat sales — no issued invoice "
          f"matches (likely owner's own Binance deposits). NEVER counted as revenue.")
    for p in unmatched:
        print(f"   {p['txid']}  {p['amountUsd']:.2f} USD  conf={p['confirmations']}")
    print("\nRevenue truth: verified sales =", f"${total_paid:.2f}", "(0 unless listed above)")
    print("Reminder: official go signal = playbeat.digital /api/payments/usdt/verify "
          "(admin session) before any delivery starts.")


if __name__ == "__main__":
    main()
