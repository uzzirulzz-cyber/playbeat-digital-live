#!/usr/bin/env python3
"""Storefront bundle patch 2026-12-06 (rev 2): beneficiary bank details on the
Manual checkout tab (owner-provided bank.txt).

Rev 2 fixes rev 1's runtime bug: rows were concatenated WITHOUT commas, so the
minified children array became a chained call `(0,D.jsxs)(...)(0,D.jsxs)(...)`
-> TypeError -> React unmounted the checkout when the Manual tab opened.
Run against the PRISTINE bundle (restore from
pbwork/index-CB80RdSZ.js.bak-bank-20261206 if rev 1 was applied).

Replaces the generic "Manual Transfer Instructions" note with a full
beneficiary-details panel:
  - Local Transfer (PKR) . NayaPay — title / bank / IBAN / account number /
    NayaPay ID, each with a Copy button (IBAN + account number copy compact,
    no spaces)
  - International Wire (USD) . JPMorgan Chase — holder / account number /
    ACH routing / wire routing / SWIFT-BIC / bank + address, Copy buttons
  - Tip line pointing Easypaisa/JazzCash/Card/Raast to the Rapid tab and
    asking for the transfer reference (TID) after paying.

The panel keeps the dynamic cart totals ($X USD / Rs Y PKR) from the
original block. Only this one JSX region is touched.

Base: pbwork/dist/assets/index-CB80RdSZ.js
Backup: pbwork/index-CB80RdSZ.js.bak-bank-20261206 (kept OUTSIDE dist/ so no
.bak ships with the deploy).
"""
import shutil
import sys

SRC = "/home/z/my-project/pbwork/dist/assets/index-CB80RdSZ.js"
BAK = "/home/z/my-project/pbwork/index-CB80RdSZ.js.bak-bank-20261206"

src = open(SRC, encoding="utf-8").read()

OLD = ('(0,D.jsxs)(`div`,{className:`rounded-xl bg-[#040d29aa] border border-[#1d4ed866] '
       'p-3 text-xs text-[#c8d3ea] space-y-1.5`,children:[(0,D.jsx)(`p`,{className:`font-bold '
       'text-[#ffd958]`,children:`Manual Transfer Instructions`}),(0,D.jsxs)(`p`,{children:['
       '`Send `,(0,D.jsxs)(`b`,{className:`text-[#f2f6ff]`,children:[`$`,E.usd.toFixed(2),` USD`]}),'
       '` or`,` `,(0,D.jsxs)(`b`,{className:`text-[#f2f6ff]`,children:[`\u20a8`,E.pkr.toLocaleString(),'
       '` PKR`]}),` via your preferred rail, then submit your transfer reference below for '
       'verification.`]})]})')

if src.count(OLD) != 1:
    print(f"FAIL: instructions-box anchor found {src.count(OLD)}x (expected 1); aborting")
    sys.exit(1)


def row(label, value, copy_value=None):
    cv = copy_value if copy_value is not None else value
    fn = ('e=>{const b=e.currentTarget;navigator.clipboard&&navigator.clipboard.writeText("%s")'
          '.then(()=>{b.textContent="Copied";setTimeout(()=>b.textContent="Copy",1600)}).catch(()=>{})}') % cv
    return ('(0,D.jsxs)(`div`,{className:`flex items-start justify-between gap-2`,children:['
            '(0,D.jsx)(`span`,{className:`text-[#9fb2e0] shrink-0 pt-0.5`,children:`%s`}),'
            '(0,D.jsxs)(`span`,{className:`flex items-center gap-1.5 min-w-0 justify-end flex-wrap`,children:['
            '(0,D.jsx)(`span`,{className:`font-mono text-[#f2f6ff] text-right break-all`,children:`%s`}),'
            '(0,D.jsx)(`button`,{type:`button`,onClick:%s,className:`shrink-0 rounded-md border '
            'border-[#2f8bff66] bg-[#0b2a8a66] px-1.5 py-0.5 text-[9.5px] font-bold text-[#8fd0ff] '
            'cursor-pointer hover:bg-[#0b2a8a]`,children:`Copy`})]})]})') % (label, value, fn)


def rows(items):
    return ','.join(row(l, v, c) for (l, v, c) in items)


LOCAL = ('(0,D.jsxs)(`div`,{className:`rounded-lg bg-[#051239aa] border border-[#1d4ed855] p-2.5 '
         'space-y-1.5`,children:[(0,D.jsx)(`p`,{className:`font-bold text-[#8fd0ff]`,'
         'children:`Local Transfer (PKR) \u00b7 NayaPay`}),'
         + rows([
             ("Account Title", "PLAYBEAT DIGITAL (PRIVATE) LIMITED", None),
             ("Bank", "NayaPay", None),
             ("IBAN", "PK67 NAYA 7887 2745 0402 5902", "PK67NAYA7887274504025902"),
             ("Account Number", "7887 2745 0402 5902", "7887274504025902"),
             ("NayaPay ID", "playbeatdigital@nayapay", None),
         ])
         + ']}),')

INTL = ('(0,D.jsxs)(`div`,{className:`rounded-lg bg-[#051239aa] border border-[#1d4ed855] p-2.5 '
        'space-y-1.5`,children:[(0,D.jsx)(`p`,{className:`font-bold text-[#8fd0ff]`,'
        'children:`International Wire (USD) \u00b7 JPMorgan Chase`}),'
        + rows([
            ("Account Holder", "PLAYBEAT DIGITAL (PRIVATE) LIMITED", None),
            ("Account Number", "30000001028806", None),
            ("ACH Routing", "028000024", None),
            ("Wire Routing", "021000021", None),
            ("SWIFT / BIC", "CHASUS33", None),
            ("Bank", "JP MORGAN CHASE BANK, N.A.", None),
            ("Bank Address", "383 MADISON AVENUE, NEW YORK, NY10179", None),
        ])
        + ']}),')

NEW = ('(0,D.jsxs)(`div`,{className:`rounded-xl bg-[#040d29aa] border border-[#1d4ed866] p-3 '
       'text-xs text-[#c8d3ea] space-y-2.5`,children:['
       '(0,D.jsx)(`p`,{className:`font-bold text-[#ffd958]`,children:`Manual Transfer '
       'Instructions \u2014 Beneficiary Details`}),'
       '(0,D.jsxs)(`p`,{children:[`Send `,(0,D.jsxs)(`b`,{className:`text-[#f2f6ff]`,children:['
       '`$`,E.usd.toFixed(2),` USD`]}),` or`,` `,(0,D.jsxs)(`b`,{className:`text-[#f2f6ff]`,'
       'children:[`\u20a8`,E.pkr.toLocaleString(),` PKR`]}),` to the official PlayBeat Digital '
       '(Private) Limited accounts below, then submit your transfer reference below for '
       'verification.`]}),'
       + LOCAL + INTL +
       '(0,D.jsx)(`p`,{className:`text-[10.5px] text-[#8ca3cf] leading-relaxed`,children:`For '
       'Easypaisa / JazzCash / Card / Raast use the Rapid Gateway tab (instant confirmation). '
       'After a bank transfer, paste the transaction reference (TID) below \u2014 verification is '
       'usually done within minutes during business hours.`})]})')

shutil.copyfile(SRC, BAK)
src = src.replace(OLD, NEW)
open(SRC, "w", encoding="utf-8").write(src)
print("backup ->", BAK)
print("patched: manual beneficiary-details panel (NayaPay PKR + Chase USD wire, copy buttons, comma-joined rows)")
print("OK — wrote", SRC, f"({len(src)} bytes)")
