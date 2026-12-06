#!/usr/bin/env python3
"""Worker patch 2026-12-06: publish the company bank accounts (owner-provided
bank.txt) as machine-readable config for the Manual payment rail.

1. New module constant BANK_RAILS after the USDT_RAIL block:
   - local (PKR): NayaPay — account title / bank / IBAN / account number / NayaPay ID
   - international (USD): JP Morgan Chase wire — title / account number /
     ACH routing / wire routing / SWIFT-BIC / bank + address
2. storeConfig() /api/config now returns manualBank: { local, international }
   so the storefront and admin can render the beneficiary details from the
   worker (single source of truth). No route/auth changes.

Base: pbwork/worker.final.js. Backup: worker.final.js.bak-bank-20261206.
Exact-match anchored; aborts untouched if any anchor is missing.
"""
import shutil
import sys

SRC = "/home/z/my-project/pbwork/worker.final.js"
BAK = SRC + ".bak-bank-20261206"

src = open(SRC, encoding="utf-8").read()
applied = []


def rep(name, old, new, count=1):
    global src
    n = src.count(old)
    if n != count:
        print(f"FAIL [{name}]: anchor found {n}x (expected {count}); aborting, nothing written")
        sys.exit(1)
    src = src.replace(old, new)
    applied.append(name)


# ── P1: BANK_RAILS constant (right before usdtConfigPayload) ────────────────
BANK_RAILS = '''var BANK_RAILS = {
  local: {
    currency: "PKR",
    label: "Local Transfer (PKR) \\u00b7 NayaPay",
    accountTitle: "PLAYBEAT DIGITAL (PRIVATE) LIMITED",
    bank: "NayaPay",
    iban: "PK67 NAYA 7887 2745 0402 5902",
    ibanCompact: "PK67NAYA7887274504025902",
    accountNumber: "7887 2745 0402 5902",
    accountNumberCompact: "7887274504025902",
    nayaPayId: "playbeatdigital@nayapay"
  },
  international: {
    currency: "USD",
    label: "International Wire (USD) \\u00b7 JPMorgan Chase",
    accountTitle: "PLAYBEAT DIGITAL (PRIVATE) LIMITED",
    bank: "JP MORGAN CHASE BANK, N.A.",
    bankAddress: "383 MADISON AVENUE, NEW YORK, NY10179",
    accountNumber: "30000001028806",
    achRouting: "028000024",
    wireRouting: "021000021",
    swiftBic: "CHASUS33"
  }
};
function usdtConfigPayload() {'''

rep(
    "BANK_RAILS constant",
    "function usdtConfigPayload() {",
    BANK_RAILS,
)

# ── P2: storeConfig returns manualBank (anchor pinned to storeConfig tail) ──
rep(
    "storeConfig manualBank",
    """    usdt: { configured: true, network: USDT_RAIL.network, address: USDT_RAIL.address, confirmationsRequired: USDT_RAIL.confirmationsRequired }
  };
}
__name(storeConfig, "storeConfig");""",
    """    usdt: { configured: true, network: USDT_RAIL.network, address: USDT_RAIL.address, confirmationsRequired: USDT_RAIL.confirmationsRequired },
    manualBank: { local: BANK_RAILS.local, international: BANK_RAILS.international }
  };
}
__name(storeConfig, "storeConfig");""",
)

shutil.copyfile(SRC, BAK)
open(SRC, "w", encoding="utf-8").write(src)
print("backup ->", BAK)
for a in applied:
    print("patched:", a)
print("OK — wrote", SRC, f"({len(src)} bytes)")
