#!/usr/bin/env python3
"""Extract ACCOUNT_PAGE_TEMPLATE (and LOGIN_PAGE_TEMPLATE) from worker.final.js
into unescaped HTML files for inspection."""
import re, json, os

SRC = "/home/z/my-project/pbwork/worker.final.js"
OUT_DIR = "/home/z/my-project/pbwork/tmp"

with open(SRC, "r", encoding="utf-8") as f:
    src = f.read()

def extract(var_name, out_name):
    # find: var VAR = "...";   (single JS double-quoted string, possibly multiline with \n escapes)
    m = re.search(r'var ' + var_name + r' = ("(?:[^"\\]|\\.)*");', src, re.S)
    if not m:
        print("NOT FOUND:", var_name)
        return False
    raw = m.group(1)
    # JS string escapes -> python: decode using json (valid JSON string syntax)
    val = json.loads(raw)
    out_path = os.path.join(OUT_DIR, out_name)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(val)
    print(f"{var_name}: {len(val)} chars -> {out_path}")
    return True

extract("ACCOUNT_PAGE_TEMPLATE", "account-current.html")
extract("LOGIN_PAGE_TEMPLATE", "login-current.html")
