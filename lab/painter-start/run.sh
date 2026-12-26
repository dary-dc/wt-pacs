#!/usr/bin/env bash
# Parent and change interleaved in a seeded order, ROUNDS rounds of time.mjs: docs/client/evidence/painter-start.md.
#   S=<dir holding the parent/ and change/ work trees> SERIES=ct.sbnd OUT=rows.jsonl [ROUNDS=15] run.sh
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
export NODE_PATH="${NODE_PATH:-$(npm root -g)}"
order() { python3 -c "import random,sys; r=random.Random(int(sys.argv[1])); a=['parent','change']; r.shuffle(a); print(*a)" "$1"; }
for ((k = 0; k < ${ROUNDS:-15}; k++)); do
  for arm in $(order "$((20261226 + k))"); do
    (cd "$S/$arm" && node "$HERE/time.mjs" --series "$SERIES" --arm "$arm" --round "$k" --out "$OUT" | sed "s/^/time $k $arm /")
  done
done
