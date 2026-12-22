#!/usr/bin/env bash
# Parent and change interleaved in a seeded order: locate.mjs (count.mjs plus the raw profile; 1 round each) for COUNT_ROUNDS rounds, then time.mjs for TIME_ROUNDS.
#   S=<dir holding the parent/ and change/ work trees> SERIES=ct.sbnd OUT=<rows dir> run.sh
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
export NODE_PATH="${NODE_PATH:-$(npm root -g)}"
order() { python3 -c "import random,sys; r=random.Random(int(sys.argv[1])); a=['parent','change']; r.shuffle(a); print(*a)" "$1"; }
for ((k = 0; k < ${COUNT_ROUNDS:-5}; k++)); do
  for arm in $(order "$((20261222 + k))"); do
    (mkdir -p "$OUT/profiles/$arm-$k" && cd "$S/$arm" && PROFILE_DIR="$OUT/profiles/$arm-$k" node lab/waste-client/locate.mjs --series "$SERIES" --rounds 1 --out "$OUT/count-$arm.jsonl" | sed "s/^/count $k $arm /")
  done
done
for ((k = 0; k < ${TIME_ROUNDS:-7}; k++)); do
  for arm in $(order "$((20261322 + k))"); do
    (cd "$S/$arm" && node "$HERE/time.mjs" --series "$SERIES" --arm "$arm" --round "$k" --out "$OUT/time.jsonl" | sed "s/^/time $k $arm /")
  done
done
