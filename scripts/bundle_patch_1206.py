#!/usr/bin/env python3
"""Storefront bundle patch 2026-12-06 (owner instruction: Rapid Gateway LIVE,
remove demo/testing PayPal and test tooling). Surgical edits on
pbwork/dist/assets/index-CB80RdSZ.js:

1. Remove the checkout "Gateway Environment" TEST/LIVE toggle and the
   TEST_SCENARIO Override + Magic Amount sandbox fields (LIVE-only now;
   the environment state S keeps its initial value o.rapid.environment
   which /api/config now returns as "LIVE").
2. Remove the "Trigger Signed Webhook" (simulate-webhook) button from the
   rapid session panel (testing endpoint removed server-side too).
3. Replace the sandbox-session helper text with LIVE-mode instructions.

No other JSX is touched. Backup: index-CB80RdSZ.js.bak-1206b.
"""
import shutil
import sys

SRC = "/home/z/my-project/pbwork/dist/assets/index-CB80RdSZ.js"
BAK = SRC + ".bak-1206b"

src = open(SRC, encoding="utf-8").read()
applied = []


def rep(name, old, new):
    global src
    n = src.count(old)
    if n != 1:
        print(f"FAIL [{name}]: anchor found {n}x (expected 1); aborting, nothing written")
        sys.exit(1)
    src = src.replace(old, new)
    applied.append(name)


# 1. TEST/LIVE toggle + TEST_SCENARIO + Magic Amount block
start_anchor = "(0,D.jsxs)(`div`,{className:`rounded-xl bg-[#040d29aa] border border-[#1d4ed866] p-3 space-y-2.5`"
s = src.find(start_anchor)
if s < 0:
    print("FAIL: toggle div anchor not found")
    sys.exit(1)
ie_after = src.find("),ie?", s)
if ie_after < 0 or ie_after - s > 4000:
    print("FAIL: toggle div end marker not found or too far")
    sys.exit(1)
block = src[s : ie_after + 1]  # the D.jsxs call incl. closing paren
for must in ("[`TEST`,`LIVE`].map", "TEST_SCENARIO", "Magic Amount"):
    if must not in block:
        print(f"FAIL: toggle block missing expected content: {must}")
        sys.exit(1)
src = src[:s] + src[ie_after + 2 :]  # drop block + the following comma
applied.append("remove TEST/LIVE toggle + sandbox fields")

# 2. Remove the "Trigger Signed Webhook" button
webhook_btn = "(0,D.jsxs)(`button`,{type:`button`,disabled:ye,onClick:Pe,className:`ob rounded-full h-9 text-xs font-bold bg-[#061236] hover:bg-[#0b2a8a] inline-flex items-center justify-center gap-1.5 cursor-pointer`,children:[(0,D.jsx)(it,{className:`w-3.5 h-3.5 text-[#1ea0ff]`}),`Trigger Signed Webhook`]})"
n = src.count(webhook_btn)
if n != 1:
    print(f"FAIL: webhook button anchor found {n}x")
    sys.exit(1)
if src.count("," + webhook_btn) != 1:
    print("FAIL: webhook button separator not found")
    sys.exit(1)
src = src.replace("," + webhook_btn, "")
applied.append("remove Trigger Signed Webhook (simulate) button")

# 3. Sandbox session text -> LIVE instructions
rep(
    "sandbox session text",
    "`Sandbox session (${ie.order.orderId}) ready. Use server-side verification or signed HMAC webhook below to complete test fulfillment.`",
    "`LIVE Rapid Gateway session ${ie.order.orderId} created. Open the Rapid Gateway payment page to pay (Easypaisa / JazzCash / Card / Bank / Raast), then press Verify Server Status below \\u2014 keys dispatch on confirmation.`",
)

shutil.copyfile(SRC, BAK)
open(SRC, "w", encoding="utf-8").write(src)
print("backup ->", BAK)
for a in applied:
    print("patched:", a)
print("OK — wrote", SRC, f"({len(src)} bytes)")
