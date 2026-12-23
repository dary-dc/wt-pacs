#!/usr/bin/env bash
# ROUNDS rounds of the session on each series, in an order seeded by SEED: docs/queue/WASTE-DECODE/page.md §Method.
#   lab/waste-decode/run.sh OUT.jsonl NAME=SERIES.sbnd[+EXACT.sbnd] ...
set -euo pipefail
OUT=$1; shift
order=$(python3 -c 'import random, sys; r = random.Random(int(sys.argv[1])); a = sys.argv[3:]
for k in range(int(sys.argv[2])): r.shuffle(a); print(*[f"{k}:{x}" for x in a])' "${SEED:-20261222}" "${ROUNDS:-3}" "$@")
for cell in $order; do
  round=${cell%%:*}; rest=${cell#*:}; name=${rest%%=*}; sbnd=${rest#*=}; exact=()
  [[ $sbnd == *+* ]] && { exact=(--exact "${sbnd#*+}"); sbnd=${sbnd%%+*}; }
  echo "round $round $name"
  timeout 300 node "$(dirname "$0")/count.mjs" --series "$sbnd" "${exact[@]}" --label "$name/r$round" --out "$OUT" >/dev/null 2>&1 || echo "round $round $name: failed $?"
done
