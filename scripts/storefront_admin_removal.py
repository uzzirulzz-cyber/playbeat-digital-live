#!/usr/bin/env python3
"""Surgical edits on the PlayBeat storefront bundle (v2 - fixed expression scanner).
Restores from backup first, then:
1. Remove header 'Admin' button (desktop nav)
2. Remove mobile menu 'Admin' row
3. Remove footer 'Merchant Admin Portal' link
4. /admin path view -> redirect to https://admin.playbeat.digital/
5. hash '#/admin' view -> redirect to https://admin.playbeat.digital/
"""
import re, shutil, sys

BUNDLE = '/home/z/my-project/pbwork/dist/assets/index-CB80RdSZ.js'
BACKUP = '/home/z/my-project/scripts/bundle_backup_index-CB80RdSZ.js'

def find_call_end(s, start):
    """start = index of '(' of `(0,D.jsx)(args)`. Returns index AFTER args close paren."""
    n = len(s)

    def scan_group(i, opener):
        closer = {'(': ')', '[': ']', '{': '}'}[opener]
        depth = 0
        while i < n:
            c = s[i]
            if c in '\'"`':
                quote = c
                i += 1
                while i < n:
                    if s[i] == '\\':
                        i += 2
                        continue
                    if s[i] == quote:
                        break
                    i += 1
            elif c == opener:
                depth += 1
            elif c == closer:
                depth -= 1
                if depth == 0:
                    return i + 1
            i += 1
        raise ValueError('unbalanced group')

    end = scan_group(start, '(')          # callee group (0,D.jsx)
    while end < n and s[end] in ' \n\t':
        end += 1
    if end >= n or s[end] != '(':
        raise ValueError('no args group after callee')
    return scan_group(end, '(')           # args group

def replace_expr(src, marker, replacement, label, expect=1):
    ms = [m.start() for m in re.finditer(re.escape(marker), src)]
    if len(ms) != expect:
        print('ABORT %s: found %d occurrences (expected %d)' % (label, len(ms), expect))
        sys.exit(1)
    for pos in reversed(ms):
        end = find_call_end(src, pos)
        src = src[:pos] + replacement + src[end:]
    print('OK %s: replaced %d expr(s)' % (label, len(ms)))
    return src

# restore pristine bundle (idempotent)
shutil.copy(BACKUP, BUNDLE)
src = open(BUNDLE, encoding='utf-8').read()
orig_len = len(src)

# E1 header Admin button (callee=(0,D.jsxs)
src = replace_expr(
    src,
    '(0,D.jsxs)(`button`,{type:`button`,onClick:()=>t(`admin`),"aria-current"',
    'null', 'E1 header Admin button')

# E2 mobile menu admin row
src = replace_expr(
    src,
    '(0,D.jsxs)(`button`,{type:`button`,onClick:()=>{t(`admin`),g(!1)}',
    'null', 'E2 mobile menu Admin row')

# E3 footer Merchant Admin Portal (callee=(0,D.jsx)
src = replace_expr(
    src,
    '(0,D.jsx)(`li`,{children:(0,D.jsx)(`button`,{type:`button`,onClick:()=>t(`admin`),className:`hover:text-[#ffd958] cursor-pointer`,children:`Merchant Admin Portal`})})',
    'null', 'E3 footer Merchant Admin Portal')

# E4 path-based view detection -> redirect
m4 = 'if(e===`/admin`)return`admin`;'
r4 = ('if(e===`/admin`){location.replace("https://admin.playbeat.digital/");'
      'return`digital-store`;}')
if src.count(m4) != 1:
    print('ABORT E4: %d occurrences' % src.count(m4)); sys.exit(1)
src = src.replace(m4, r4)
print('OK E4 path detect -> redirect')

# E5 hash-based view detection -> redirect
m5 = ':t===`admin`?`admin`:`digital-store`'
r5 = ':t===`admin`?(location.replace("https://admin.playbeat.digital/"),`digital-store`):`digital-store`'
c5 = src.count(m5)
if c5 < 1:
    print('ABORT E5: no occurrence'); sys.exit(1)
src = src.replace(m5, r5)
print('OK E5 hash detect -> redirect (%d spot(s))' % c5)

open(BUNDLE, 'w', encoding='utf-8').write(src)
print('bundle: %d -> %d bytes' % (orig_len, len(src)))

# integrity checks
leftover_null = len(re.findall(r'null\(`', src))
leftover_admin = src.count('t(`admin`)') + src.count('Merchant Admin Portal')
print('leftover null(` calls: %d (must be 0)' % leftover_null)
print('leftover admin entries: %d (must be 0)' % leftover_admin)
if leftover_null or leftover_admin:
    sys.exit(2)

import subprocess
r = subprocess.run(['node', '--check', BUNDLE], capture_output=True, text=True)
print('node --check:', 'PASS' if r.returncode == 0 else 'FAIL\n' + r.stderr[:800])
sys.exit(r.returncode)
