#!/usr/bin/env bash
# The cells of docs/av1/groups.md's last section. Timed: Q 8, three repeats, G shuffled within each, one encode at a time.
# Then Q 4 and 12, once each, JOBS at a time (their CPU is not quoted). Repeat 0 also decodes and measures quality.
#
#   DATA=lab/av1/data BUILD=ingest/.build lab/av1/group-one/run.sh SET ...
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
DATA="${DATA:-$ROOT/lab/av1/data}" BUILD="${BUILD:-$ROOT/ingest/.build}" JOBS="${JOBS:-4}"
PY="${PY:-$ROOT/lab/av1/.venv/bin/python}"
ROWS="$HERE/rows"
mkdir -p "$ROWS"
seed() { openssl enc -aes-256-ctr -pass "pass:$1" -nosalt </dev/zero 2>/dev/null; }

for repeat in 0 1 2; do
  for set in "$@"; do
    cells=$(printf "%s\n" 1 2 4 8 16 | shuf --random-source=<(seed "$set$repeat") | sed "s/.*/$set:&:8:$repeat/")
    "$PY" "$HERE/bytes.py" "$DATA" "$BUILD" "$ROWS/timed.jsonl" $cells
  done
done

for set in "$@"; do for g in 1 2 4 8 16; do for q in 4 12; do echo "$set:$g:$q:0"; done; done; done |
  xargs -P "$JOBS" -n 1 "$PY" "$HERE/bytes.py" "$DATA" "$BUILD" "$ROWS/ladder.jsonl"
