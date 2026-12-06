#!/usr/bin/env python3
"""Replace ACCOUNT_PAGE_TEMPLATE in worker.final.js with the new account page.
Also validates the new page's script syntax with node before patching."""
import io, json, re, subprocess, sys

PAGE = "/home/z/my-project/pbwork/account-page-new.html"
WORKER = "/home/z/my-project/pbwork/worker.final.js"

src = io.open(PAGE, encoding="utf-8").read()

# --- sanity checks on the page ---
assert src.count("__ACCOUNT_USER__") == 1, "ACCOUNT_USER placeholder count != 1"
assert src.count("__API_KEY__") == 1, "API_KEY placeholder count != 1"
m = re.search(r"<script>(.*)</script>", src, re.S)
assert m, "script block not found"
with open("/home/z/my-project/pbwork/tmp/account-script.js", "w", encoding="utf-8") as f:
    f.write(m.group(1))
r = subprocess.run(["node", "--check", "/home/z/my-project/pbwork/tmp/account-script.js"],
                   capture_output=True, text=True)
if r.returncode != 0:
    print("JS SYNTAX ERROR:\n" + r.stderr)
    sys.exit(1)
print("page script syntax OK;", len(src), "chars")

# --- patch worker ---
wsrc = io.open(WORKER, encoding="utf-8").read()
pat = re.compile(r'var ACCOUNT_PAGE_TEMPLATE = "(?:[^"\\]|\\.)*";')
matches = pat.findall(wsrc)
assert len(matches) == 1, "expected exactly 1 ACCOUNT_PAGE_TEMPLATE, got %d" % len(matches)
escaped = json.dumps(src)  # produces a valid JS double-quoted string literal
new_var = "var ACCOUNT_PAGE_TEMPLATE = " + escaped + ";"
wsrc2 = pat.sub(lambda _m: new_var, wsrc, count=1)
io.open(WORKER, "w", encoding="utf-8").write(wsrc2)
print("worker patched:", len(wsrc), "->", len(wsrc2), "chars")
