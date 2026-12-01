#!/usr/bin/env bash
# CACHE-WRITE-CELLS: L as each timed DBT volume's fill, decoded then coded, none against both OPFS arms (README §Fills):
#   bash lab/cache-arms/rows/fills-1201.sh [KEY...]
set -uo pipefail
cd "$(dirname "$0")/../../.."
OUT=lab/cache-arms/rows/chromium-1201
export NODE_PATH=$(npm root -g)
mkdir -p "$OUT"
for key in "${@:-a1-decoded b1-decoded c1-decoded a1-coded b1-coded c1-coded}"; do for k in $key; do
  [ -s "$OUT/$k.jsonl" ] && continue
  echo "$(date -u +%FT%TZ) start $k"
  node lab/cache-arms/run.mjs --cell L --size "$k" --arms none,opfs-async,opfs-sync --rounds 6 \
    --pilot lab/cache-arms/pilot-chromium.json --out "$OUT/$k.running" && mv "$OUT/$k.running" "$OUT/$k.jsonl"
  echo "$(date -u +%FT%TZ) end $k"
  git add "$OUT" && git commit -qm "lab/cache-arms/rows/chromium-1201: $k (CACHE-WRITE-CELLS)" &&
    { git pull -q --rebase origin claude/cache-arms; git push -q origin HEAD:claude/cache-arms; }
done; done
