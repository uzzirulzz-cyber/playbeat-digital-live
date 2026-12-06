#!/bin/bash
# Full crawl: category listing pages -> product JSONL
set -u
source /home/z/my-project/scripts/ef-driver.sh

CAT_FILE="/home/z/my-project/data/ef-categories.txt"
PROGRESS="/home/z/my-project/data/ef-crawl-progress.log"
RAW_DIR="/home/z/my-project/data/ef-pages"
MAXPAGES_DEFAULT="${MAXPAGES:-12}"

: > "$PROGRESS"
echo "[$(date +%T)] crawl start" >> "$PROGRESS"

total_pages_done=0
total_products=0

crawl_category() {
  local cat=$1
  local cap=$2
  local page=1
  local totalPages=1
  while [ $page -le $totalPages ] && [ $page -le $cap ]; do
    local url="https://www.electronicfirst.com/$cat?page=$page"
    [ $page -eq 1 ] && url="https://www.electronicfirst.com/$cat"
    local safe_cat="${cat//\//_}"
    local fname="$RAW_DIR/${safe_cat}__p${page}.json"
    if [ -s "$fname" ] && rg -q 'ok\\":true' "$fname"; then
      echo "skip $cat p$page (cached)" >> "$PROGRESS"
    else
      if ! open_page "$url"; then
        echo "FAIL nav $cat p$page" >> "$PROGRESS"
        return 1
      fi
      if extract_page "$fname"; then
        :
      else
        echo "FAIL extract $cat p$page" >> "$PROGRESS"
        return 1
      fi
      sleep 1
    fi
    # read maxPage from saved json
    totalPages=$(python3 -c "
import json,sys
try:
    raw=json.load(open('$fname'))
    s=json.loads(raw) if isinstance(raw,str) else raw
    print(int(s.get('maxPage',1)))
except Exception: print(1)
")
    local cnt=$(python3 -c "
import json
try:
    raw=json.load(open('$fname'))
    s=json.loads(raw) if isinstance(raw,str) else raw
    print(int(s.get('count',0)))
except Exception: print(0)
")
    total_products=$((total_products + cnt))
    total_pages_done=$((total_pages_done + 1))
    echo "[$(date +%T)] $cat p$page/$totalPages -> $cnt products (running total $total_products)" >> "$PROGRESS"
    page=$((page + 1))
  done
  return 0
}

while read -r cat cap; do
  [ -z "$cat" ] && continue
  echo "[$(date +%T)] === category $cat (cap $cap) ===" >> "$PROGRESS"
  crawl_category "$cat" "$cap" || true
done < "$CAT_FILE"

echo "[$(date +%T)] CRAWL COMPLETE pages=$total_pages_done products=$total_products" >> "$PROGRESS"
