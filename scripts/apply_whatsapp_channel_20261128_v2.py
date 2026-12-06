#!/usr/bin/env python3
"""v2: apply the owner-confirmed WhatsApp Business numbers to the storefront.

Owner input (2026-11-28, IM, after the agent's digit-count flag):
  +92 319 9980011  (wa.me/923199980011)  — 12 digits, valid PK mobile format
  +92 334 1079333  (wa.me/923341079333)  — 12 digits, valid PK mobile format;
    corrected version of the 11-digit +92 334 107333 applied earlier the same day.

Both numbers were applied in the order the owner gave them, both labeled
plainly "WhatsApp Business" (the owner did not assign roles such as
sales/support; no role is invented here).

What this does (idempotent):
  1. pbwork/home-page.html  — footer: replaces the 11-digit WhatsApp line with two 12-digit lines
  2. pbwork/privacy.html    — §13 contact box: same replacement
  3. pbwork/terms.html      — §11 contact box: same replacement
  4. pbwork/worker.final.js — embedded HOME_PAGE_HTML / PRIVACY_HTML / TERMS_HTML refreshed

Run AFTER scripts/apply_whatsapp_channel_20261128.py; safe to run repeatedly.
"""
import json, re, subprocess

ROOT = "/home/z/my-project"
HOME = f"{ROOT}/pbwork/home-page.html"
PRIVACY = f"{ROOT}/pbwork/privacy.html"
TERMS = f"{ROOT}/pbwork/terms.html"
WORKER = f"{ROOT}/pbwork/worker.final.js"

OLD_RAW = "92334107333"          # 11-digit number from the earlier patch — removed
NEW = [                          # (raw, display) in owner-given order
    ("923199980011", "+92 319 9980011"),
    ("923341079333", "+92 334 1079333"),
]


def styled(raw, disp):
    return (
        f'<p style="color:var(--mut)">WhatsApp Business: '
        f'<a href="https://wa.me/{raw}" target="_blank" rel="noopener" '
        f'style="color:var(--gold);text-decoration:none">{disp}</a></p>'
    )


def plain(raw, disp):
    return (
        f'WhatsApp Business: <a href="https://wa.me/{raw}" target="_blank" '
        f'rel="noopener">{disp}</a><br>'
    )


def patch_file(path, old_line, new_lines, label):
    body = open(path, encoding="utf-8").read()
    assert old_line in body, f"{label}: old 11-digit line not found"
    body = body.replace(old_line, new_lines, 1)
    assert OLD_RAW not in body, f"{label}: old number still present"
    open(path, "w", encoding="utf-8").write(body)
    print(f"{label}: 11-digit line replaced with two 12-digit lines")


# ---------- 1) storefront footer ----------
old_home = (
    '<p style="color:var(--mut)">WhatsApp Business: '
    '<a href="https://wa.me/92334107333" target="_blank" rel="noopener" '
    'style="color:var(--gold);text-decoration:none">+92 334 107333</a></p>'
)
new_home = (
    "      " + styled(*NEW[0]) + "\n      " + styled(*NEW[1])
)
patch_file(HOME, old_home, new_home, "home-page.html")

# ---------- 2) privacy contact box ----------
old_plain = (
    f'WhatsApp Business: <a href="https://wa.me/{OLD_RAW}" target="_blank" '
    f'rel="noopener">+92 334 107333</a><br>'
)
new_plain = "    " + plain(*NEW[0]) + "\n    " + plain(*NEW[1])
patch_file(PRIVACY, old_plain, new_plain, "privacy.html")

# ---------- 3) terms contact box ----------
patch_file(TERMS, old_plain, new_plain, "terms.html")

# ---------- 4) worker embedded strings ----------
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
assert OLD_RAW not in final, "worker still embeds the 11-digit number"
for raw, disp in NEW:
    assert f"wa.me/{raw}" in final, f"missing wa.me/{raw} in worker"
    assert disp in final, f"missing display {disp} in worker"
assert "sales@playbeat.digital" in final
assert "function homePageResponse" in final

for path in (HOME, PRIVACY, TERMS):
    body = open(path, encoding="utf-8").read()
    assert OLD_RAW not in body, f"old number still in {path}"
    for raw, _ in NEW:
        assert f"wa.me/{raw}" in body, f"missing wa.me/{raw} in {path}"

r = subprocess.run(["node", "--check", WORKER], capture_output=True, text=True)
assert r.returncode == 0, f"node --check failed: {r.stderr[:500]}"
print("node --check: OK")
print("SANITY OK — both 12-digit WhatsApp numbers live in all 3 pages + worker; 11-digit removed")
