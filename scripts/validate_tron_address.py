#!/usr/bin/env python3
"""Validate the PlayBeat official USDT (TRC-20) receiving address.

1. Base58Check validation for TRON (prefix 0x41, 25 bytes, sha256d checksum).
2. Optional on-chain lookup via TronGrid public API (no key needed).
"""
import hashlib
import json
import sys
import urllib.request

ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"

ADDRESS = "TGTiqyvzVeJ2epbcugsY5o2YdbAX6k4M59"


def b58decode(s: str) -> bytes:
    n = 0
    for ch in s:
        if ch not in ALPHABET:
            raise ValueError(f"invalid base58 char {ch!r}")
        n = n * 58 + ALPHABET.index(ch)
    raw = n.to_bytes((n.bit_length() + 7) // 8, "big")
    pad = len(s) - len(s.lstrip("1"))
    return b"\x00" * pad + raw


def validate_tron(addr: str) -> dict:
    if len(addr) != 34 or not addr.startswith("T"):
        return {"ok": False, "reason": "length/prefix"}
    raw = b58decode(addr)
    if len(raw) != 25:
        return {"ok": False, "reason": f"decoded length {len(raw)} != 25"}
    payload, checksum = raw[:-4], raw[-4:]
    calc = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    return {"ok": checksum == calc, "hex": payload.hex(), "version": payload[0]}


def on_chain(addr: str) -> dict:
    url = f"https://api.trongrid.io/v1/accounts/{addr}"
    req = urllib.request.Request(url, headers={"accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.loads(r.read().decode())
        accounts = data.get("data", [])
        info = accounts[0] if accounts else None
        return {
            "reachable": True,
            "exists_on_chain": bool(info),
            "create_time": info.get("create_time") if info else None,
            "balance_trx_sun": info.get("balance") if info else None,
        }
    except Exception as e:  # noqa: BLE001
        return {"reachable": False, "error": str(e)[:200]}


def main() -> int:
    res = validate_tron(ADDRESS)
    print("local checksum:", res)
    if not res.get("ok"):
        print("ADDRESS INVALID — refusing to configure")
        return 1
    oc = on_chain(ADDRESS)
    print("on-chain:", json.dumps(oc, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
