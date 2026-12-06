#!/usr/bin/env python3
"""Apply the PlayBeat Premium CSS direction to the storefront (owner request,
2026-11-28: "apply the css update store front and admin panel").

The uploaded admin package is scoped to the admin panel only, so the
storefront gets the same visual DIRECTION as an appended, clearly-marked
CSS layer (navy foundation kept; gold secondary accents remapped to the
premium blue #2563eb / cyan #22d3ee lighting; premium gradient primary
buttons; Inter-first stack). The original look is recoverable by deleting
the marked block.

What this does (idempotent):
  1. pbwork/home-page.html  — premium accent layer appended before </style>
  2. pbwork/privacy.html    — premium accent layer appended before </style>
  3. pbwork/terms.html      — premium accent layer appended before </style>
  4. pbwork/worker.final.js — embedded HOME_PAGE_HTML / PRIVACY_HTML /
     TERMS_HTML strings refreshed via JS-string rescanning

Run AFTER scripts/apply_whatsapp_channel_20261128_v2.py; safe to re-run.
"""
import json, re, subprocess

ROOT = "/home/z/my-project"
HOME = f"{ROOT}/pbwork/home-page.html"
PRIVACY = f"{ROOT}/pbwork/privacy.html"
TERMS = f"{ROOT}/pbwork/terms.html"
WORKER = f"{ROOT}/pbwork/worker.final.js"

MARKER = "PB-PREMIUM-STOREFRONT"

HOME_LAYER = """/* PB-PREMIUM-STOREFRONT — PlayBeat Premium accent layer (applied 2026-11-28)
   Direction from the owner-approved admin theme: navy foundation (kept),
   blue #2563eb primary, cyan #22d3ee accent lighting, silver/chrome text
   surfaces. Delete this block to restore the previous gold accents. */
:root{--gold:#22d3ee;--gold2:#0ea5e9}
body{font-family:Inter,"Segoe UI",system-ui,Arial,sans-serif}
:focus-visible{outline:2px solid #22d3ee;outline-offset:2px}
.btn.gold{background:linear-gradient(135deg,#2f7cf6 0%,#2563eb 55%,#1d4ed8 100%);color:#fff;box-shadow:0 6px 16px -6px #2563eb99,0 0 22px #22d3ee33}
.btn.gold:hover{transform:translateY(-2px);box-shadow:0 0 30px #22d3ee66,0 10px 24px -8px #2563ebcc}
.btn.line{background:#081c4a;border-color:#2563eb;transition:border-color .15s,box-shadow .15s}
.btn.line:hover{border-color:#22d3ee;box-shadow:0 0 18px #22d3ee44}
.globe:before{background:radial-gradient(circle,#bfeaff 0 1px,transparent 1.5px) 0 0/22px 17px,radial-gradient(circle,#9cd0ff 0 1px,transparent 1.5px) 9px 7px/31px 23px;opacity:.55;-webkit-mask:linear-gradient(#000,transparent 55%);mask:linear-gradient(#000,transparent 55%)}
.cta{background:radial-gradient(500px 200px at 85% 50%,#22d3ee3d,transparent),linear-gradient(90deg,#0a2a8a,#0b1a55 60%,#082465)}
.feat div{border-radius:14px}
.search:focus-within,.news:focus-within{border-color:#22d3ee;box-shadow:0 0 14px #22d3ee33}
"""

LEGAL_LAYER = """/* PB-PREMIUM-STOREFRONT — PlayBeat Premium accent layer (applied 2026-11-28)
   Navy foundation kept; links/brand accents move to the premium blue/cyan
   lighting. Delete this block to restore the previous periwinkle accents. */
.brand span{color:#22d3ee}
a{color:#38bdf8}
a:hover{color:#22d3ee}
nav a{color:#b9c2d4}
nav a:hover,nav a.active{color:#22d3ee}
td code,li code,p code{color:#7dd3fc}
.site-head{background:linear-gradient(180deg,#050d24,#081226)}
"""


def patch(path, layer, label):
    body = open(path, encoding="utf-8").read()
    if MARKER in body:
        print(f"{label}: premium layer already present")
        return
    assert "</style>" in body, f"{label}: </style> not found"
    body = body.replace("</style>", layer + "</style>", 1)
    assert MARKER in body
    open(path, "w", encoding="utf-8").write(body)
    print(f"{label}: premium accent layer appended ({len(layer)} chars)")


patch(HOME, HOME_LAYER, "home-page.html")
patch(PRIVACY, LEGAL_LAYER, "privacy.html")
patch(TERMS, LEGAL_LAYER, "terms.html")

# ---------- worker embedded strings ----------
def rescan_js_string(src: str, var_name: str):
    m = re.search(r'var ' + re.escape(var_name) + r' = "', src)
    assert m, f"{var_name} not found in worker"
    i = m.end()
    while i < len(src):
        ch = src[i]
        if ch == "\\":
            i += 2
            continue
        if ch == '"':
            j = i + 1
            if j < len(src) and src[j] == ";":
                j += 1
            return m.start(), j
        i += 1
    raise AssertionError(f"{var_name} closing quote not found")


w = open(WORKER, encoding="utf-8").read()
for var_name, path in (
    ("HOME_PAGE_HTML", HOME),
    ("PRIVACY_HTML", PRIVACY),
    ("TERMS_HTML", TERMS),
):
    new_js = json.dumps(open(path, encoding="utf-8").read())
    start, end = rescan_js_string(w, var_name)
    w = w[:start] + f"var {var_name} = " + new_js + w[end:]
    print(f"worker.final.js: {var_name} refreshed ({len(new_js):,} chars escaped)")

open(WORKER, "w", encoding="utf-8").write(w)

# ---------- sanity ----------
final = open(WORKER, encoding="utf-8").read()
assert final.count(MARKER) == 3, f"expected marker x3 in worker, got {final.count(MARKER)}"
for token in ["#22d3ee", "#2563eb", "wa.me/923199980011", "wa.me/923341079333",
              "sales@playbeat.digital", "function homePageResponse"]:
    assert token in final, f"missing in worker: {token}"
for path in (HOME, PRIVACY, TERMS):
    assert MARKER in open(path, encoding="utf-8").read()

r = subprocess.run(["node", "--check", WORKER], capture_output=True, text=True)
assert r.returncode == 0, f"node --check failed: {r.stderr[:500]}"
print("node --check: OK")
print("SANITY OK — premium layer present on all 3 pages + worker bundle; WhatsApp/email identities intact")
