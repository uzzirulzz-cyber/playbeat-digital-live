#!/bin/bash
# ElectronicFirst catalog crawler via CDP Chrome.
# Navigates listing pages, extracts product cards, saves raw JSON per page.
AB="agent-browser --cdp 9222"
EXTRACT_JS="/home/z/my-project/scripts/ef-extract-page.js"
OUT_DIR="/home/z/my-project/data/ef-pages"
mkdir -p "$OUT_DIR"

get_title() {
  $AB get title 2>/dev/null
}

# Recover from Cloudflare "Just a moment" by clicking the Turnstile checkbox.
recover_challenge() {
  local tries=$1
  for i in $(seq 1 $tries); do
    local title
    title=$(get_title)
    if ! echo "$title" | rg -qi "just a moment"; then
      return 0
    fi
    local ref
    ref=$($AB snapshot -i 2>/dev/null | rg -o 'checkbox "Verify you are human" \[checked=false, ref=(e[0-9a-z]+)\]' -or '$1' | head -1)
    if [ -n "$ref" ]; then
      $AB click @$ref >/dev/null 2>&1
      sleep 14
    else
      sleep 5
    fi
  done
  get_title | rg -qi "just a moment" && return 1 || return 0
}

# Open URL with challenge recovery. Retries up to 3 full attempts.
open_page() {
  local url=$1
  for attempt in 1 2 3; do
    $AB open "$url" --timeout 45000 >/dev/null 2>&1
    sleep 3
    if recover_challenge 3; then
      sleep 1
      return 0
    fi
    sleep 5
  done
  return 1
}

# Extract current page, save to output file
extract_page() {
  local outfile=$1
  $AB eval "$(cat $EXTRACT_JS)" > "$outfile" 2>/dev/null
  # quick sanity check (output is a JSON-quoted string: {\"ok\":true,...})
  rg -q 'ok\\":true' "$outfile"
}

echo "[$(date +%T)] driver ready"
