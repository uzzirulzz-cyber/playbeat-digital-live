#!/usr/bin/env python3
"""Replace LOGIN_PAGE_TEMPLATE in pbwork/worker.final.js with the redesigned
sign-in/sign-up page (owner's dark design, wired to the existing Firebase
auth flow). Idempotent: safe to re-run.

- Preserves the __API_KEY__ placeholder (the /login route handler injects the
  Firebase web key server-side exactly as before: template.replace("__API_KEY__", key)).
- Keeps LOGIN_NOT_CONFIGURED_HTML untouched.
"""
import json, subprocess, sys
from pathlib import Path

WORKER = Path("/home/z/my-project/pbwork/worker.final.js")
PAGE = Path("/home/z/my-project/pbwork/login-page-redesign.html")
BACKUP = Path("/home/z/my-project/pbwork/worker.final.js.bak-login-20261128")

OLD_MARKER = "Checking your session&hellip;"          # present only in the OLD template
NEW_MARKERS = ["Chakra+Petch", 'id=\\"net\\"', "data:image/webp;base64",
               "firebasejs/11.6.0", 'id=\\"eq\\"', 'id=\\"step-code\\"']

src = WORKER.read_text(encoding="utf-8")
lines = src.splitlines()

idx = [i for i, l in enumerate(lines) if l.startswith("var LOGIN_PAGE_TEMPLATE = ")]
assert len(idx) == 1, f"expected exactly one LOGIN_PAGE_TEMPLATE line, found {len(idx)} at {idx}"
i = idx[0]

if 'data:image/webp;base64' in lines[i] and NEW_MARKERS[0] in lines[i]:
    print("already applied — LOGIN_PAGE_TEMPLATE contains the redesign; nothing to do")
    sys.exit(0)

if not BACKUP.exists():
    BACKUP.write_text(src, encoding="utf-8")
    print(f"backup written: {BACKUP}")

html = PAGE.read_text(encoding="utf-8")
new_line = "var LOGIN_PAGE_TEMPLATE = " + json.dumps(html, ensure_ascii=True) + ";"

# pre-checks on the new line
assert new_line.count("__API_KEY__") == 1, "__API_KEY__ placeholder must appear exactly once"
assert OLD_MARKER not in new_line, "old template marker must not leak into the new template"
for m in NEW_MARKERS:
    assert m in new_line, f"missing new marker in template line: {m}"

old_size = len(lines[i])
pre_key_count = src.count("__API_KEY__")
lines[i] = new_line
out = "\n".join(lines) + ("\n" if src.endswith("\n") else "")
assert src.endswith("\n"), "expected worker to end with newline"
WORKER.write_text(out, encoding="utf-8")

# post-checks on the written file
chk = WORKER.read_text(encoding="utf-8")
assert chk.count(OLD_MARKER) == 0, "old marker still present after patch"
# the placeholder also lives in other templates/handlers (account page, bridge);
# the total count must be unchanged by this patch (template swaps 1-for-1)
assert chk.count("__API_KEY__") == pre_key_count, \
    f"__API_KEY__ count changed: {pre_key_count} -> {chk.count('__API_KEY__')}"
assert chk.count("data:image/png") == 0, "a PNG data URI is still present somewhere in the worker"
for m in NEW_MARKERS:
    assert m in chk, f"missing marker after patch: {m}"

r = subprocess.run(["node", "--check", str(WORKER)], capture_output=True, text=True)
assert r.returncode == 0, f"node --check failed:\n{r.stderr}"
print(f"patched line {i+1}: {old_size} -> {len(new_line)} chars")
print(f"worker size: {len(src)} -> {len(out)} bytes")
print("node --check: PASS")
print("all assertions passed")
