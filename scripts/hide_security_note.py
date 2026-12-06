#!/usr/bin/env python3
"""Hide the 'Secured by Firebase Authentication...' security note
on the PlayBeat Digital storefront landing bundle.

Replaces the single <p> JSX expression that renders the note with `null`,
so the React tree stays valid and nothing else shifts.

Targets (served copies):
  - pbwork/dist/assets/index-CB80RdSZ.js      (dist copy)
  - pbwork/live-assets/index-CB80RdSZ.js      (live copy)
Backups of the originals are written next to this script.
"""

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/z/my-project")
SCRIPTS = ROOT / "scripts"
BUNDLES = [
    ROOT / "pbwork/dist/assets/index-CB80RdSZ.js",
    ROOT / "pbwork/live-assets/index-CB80RdSZ.js",
]

# Exact JSX expression rendered on the landing page auth section.
OLD = (
    "(0,D.jsx)(`p`,{className:`mt-4 text-[10.5px] text-center text-[#9eb2db] "
    "leading-relaxed`,children:`Secured by Firebase Authentication. Your "
    "profile & LIVE TV watchlist sync privately to your account.`})"
)
NEW = "null"

def main() -> int:
    ok = True
    for bundle in BUNDLES:
        if not bundle.exists():
            print(f"MISSING: {bundle}")
            ok = False
            continue

        src = bundle.read_text(encoding="utf-8")
        count = src.count(OLD)
        if count != 1:
            print(f"SKIP {bundle.relative_to(ROOT)}: expected 1 occurrence, found {count}")
            ok = False
            continue

        backup = SCRIPTS / (bundle.name + ".pre-hide-note.bak")
        shutil.copy2(bundle, backup)

        patched = src.replace(OLD, NEW)
        assert patched.count("Secured by Firebase Authentication") == 0
        bundle.write_text(patched, encoding="utf-8")

        # JS syntax check on the patched bundle
        proc = subprocess.run(
            ["node", "--check", str(bundle)],
            capture_output=True, text=True,
        )
        status = "OK" if proc.returncode == 0 else f"SYNTAX FAIL: {proc.stderr[:300]}"
        print(f"{bundle.relative_to(ROOT)}: patched (backup -> {backup.name}) [{status}]")
        if proc.returncode != 0:
            # roll back on failure
            shutil.copy2(backup, bundle)
            print("  rolled back from backup")
            ok = False

    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
