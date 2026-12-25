#!/usr/bin/env bash
# Two downloader.js arms interleaved, 6 rounds, each round's order seeded: claude/work-ledger:docs/queue/FILL-STOPS-SHORT/page.md.
#   lab/waste-decode/arms.sh PARENT.js FIX.js SERIES.sbnd OUT.jsonl
set -euo pipefail
cd "$(dirname "$0")/../.."
declare -A arm=([parent]=$1 [fix]=$2)
order=$(python3 -c 'import random; r = random.Random(20261225)
for k in range(6):
  a = ["parent", "fix"]; r.shuffle(a); print(*[f"{k}:{x}" for x in a])')
for cell in $order; do
  round=${cell%%:*}; name=${cell#*:}
  cp "${arm[$name]}" client/transport/downloader.js
  echo "round $round $name"
  timeout 300 node lab/waste-decode/count.mjs --series "$3" --label "$name/r$round" --out "$4" >/dev/null 2>&1 || echo "round $round $name: failed $?"
done
cp "$2" client/transport/downloader.js
