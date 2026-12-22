#!/usr/bin/env bash
# ROUNDS rounds of the four cells (two series × two arms), each round's order shuffled by SEED: docs/client/evidence/idle-decoders.md §Protocol.
#   lab/idle-decoders/run.sh OUT.jsonl NAME=SERIES.sbnd ...
set -euo pipefail
OUT=$1; shift
cells=(); for s in "$@"; do for arm in today idle; do cells+=("$arm:$s"); done; done
order=$(python3 -c 'import random, sys; r = random.Random(int(sys.argv[1])); a = sys.argv[3:]
for k in range(int(sys.argv[2])): r.shuffle(a); print(*[f"{k}:{x}" for x in a])' "${SEED:-20261222}" "${ROUNDS:-6}" "${cells[@]}")
for cell in $order; do
  round=${cell%%:*}; rest=${cell#*:}; arm=${rest%%:*}; rest=${rest#*:}; name=${rest%%=*}; sbnd=${rest#*=}
  echo "round $round $name $arm"
  timeout 300 node "$(dirname "$0")/session.mjs" --series "$sbnd" --arm "$arm" --label "$name/$arm/r$round" --out "$OUT" >/dev/null 2>&1 || echo "round $round $name $arm: failed $?"
done
