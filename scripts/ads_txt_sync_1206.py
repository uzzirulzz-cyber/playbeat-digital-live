#!/usr/bin/env python3
"""Ads.txt publisher sync via admin API — 2026-12-06.

Owner supplied the canonical ads.txt line:
    google.com, pub-8299018145418498, DIRECT, f08c47fec0942fa0

Live state at start:
    https://playbeattv.buzz/ads.txt  -> already serves exactly that line
    https://playbeat.digital/ads.txt -> still old default pub-9777611286139666

Route: worker admin API (POST /api/admin/login -> PATCH /api/admin/adsense/config)
which saves KV pb:adsense:config:v1 — the exact path the Integrations card uses.
Never prints the admin password or session token.
"""
import json
import os
import ssl
import sys
import urllib.error
import urllib.request

BASE = "/home/z/my-project"
ORIGIN = "https://playbeat.digital"
CTX = ssl.create_default_context()
ADMIN_PW_FILE = f"{BASE}/scripts/admin_pw_1129.txt"

TARGET_DIGITS = "8299018145418498"
TARGET_PUB = f"ca-pub-{TARGET_DIGITS}"
TARGET_LINE = f"google.com, pub-{TARGET_DIGITS}, DIRECT, f08c47fec0942fa0"
OLD_DIGITS = "9777611286139666"


def req(method, path, payload=None, bearer=None):
    headers = {"Content-Type": "application/json", "User-Agent": "playbeat-ops/1.0"}
    if bearer:
        headers["Authorization"] = "Bearer " + bearer
    data = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(ORIGIN + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(r, timeout=30, context=CTX) as resp:
        return json.load(resp)


def login():
    pw = open(ADMIN_PW_FILE).read().strip()
    try:
        r = req("POST", "/api/admin/login", {"password": pw})
    except urllib.error.HTTPError as e:
        print(f"login HTTP {e.code}: {e.read().decode(errors='replace')[:200]}")
        raise SystemExit(1)
    assert r.get("ok"), "login failed"
    tok = r["token"]
    with open(f"{BASE}/scripts/admin_token.tmp", "w") as f:
        f.write(tok)
    os.chmod(f"{BASE}/scripts/admin_token.tmp", 0o600)
    print(f"login OK (session expiresAt={r.get('expiresAt')}, token saved chmod 600, not printed)")
    return tok


def main():
    tok = login()

    # 1) current state
    st = req("GET", "/api/admin/adsense/status", bearer=tok)
    emb = st.get("embed", {}) or {}
    print("\nBEFORE (admin status):")
    print("  publisherId:", emb.get("publisherId"))
    print("  adsTxt now:")
    for ln in str(emb.get("adsTxt", "")).split("\n"):
        print("   |", ln)

    current_ads_txt = str(emb.get("adsTxt", "")).strip()
    if current_ads_txt == TARGET_LINE:
        print("\nalready serving the target line — no change needed")
        return

    # 2) build patch: set new publisher; strip stale old-publisher line from extras
    patch = {"publisherId": TARGET_PUB}
    extra_lines = [ln.strip() for ln in current_ads_txt.split("\n")[1:]
                   if ln.strip() and ln.strip() != TARGET_LINE]
    cleaned_extra = [ln for ln in extra_lines if OLD_DIGITS not in ln]
    if len(cleaned_extra) != len(extra_lines):
        patch["adsTxtExtra"] = "\n".join(cleaned_extra)
    if "adsTxtExtra" not in patch:
        patch["adsTxtExtra"] = "\n".join(cleaned_extra)

    print("\nPATCH payload (redacted):", json.dumps({
        "publisherId": patch["publisherId"],
        "adsTxtExtra": patch["adsTxtExtra"] or "(empty)",
    }))

    if "--dry" in sys.argv:
        print("dry-run — stopping before PATCH")
        return

    # 3) apply via the official config endpoint (same as Integrations card)
    pr = req("PATCH", "/api/admin/adsense/config", patch, bearer=tok)
    cfg = (pr.get("config") or {})
    print("PATCH ok:", pr.get("ok"), "-> publisherId:", cfg.get("publisherId"))

    # 4) verify via admin status
    st2 = req("GET", "/api/admin/adsense/status", bearer=tok)
    served = str((st2.get("embed") or {}).get("adsTxt", "")).strip()
    print("\nAFTER (admin status) ads.txt:")
    for ln in served.split("\n"):
        print("   |", ln)
    print("MATCH == target:", served == TARGET_LINE)


if __name__ == "__main__":
    main()
