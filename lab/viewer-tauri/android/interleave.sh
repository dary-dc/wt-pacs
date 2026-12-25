#!/usr/bin/env bash
# The rounds of docs/native/evidence/viewer-in-tauri.md §Where the start stops on one WebView: the Tauri app served by
# 2.4.0's loop (localhost-serial) and by a thread per connection (localhost-own), and the plain shell, each round's order
# drawn from SEED; an arm stops on this WebView at its third stall.
#   lab/viewer-tauri/android/interleave.sh SERIES.sbnd METADATA.json WEBVIEW_LABEL   as android/run.sh and lab/viewer-shell/android/run.sh need
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2 LABEL=$3
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
export OUT

stalls() {
  [[ -f $OUT/rows.jsonl ]] || { echo 0; return; }
  python3 -I -c 'import json, sys
rows = [json.loads(l) for l in open(sys.argv[1])]
timed_out = lambda x: isinstance(x, dict) and ("timeout" in x or timed_out(x.get("before")))
print(sum(r["runtime"] == sys.argv[2] and timed_out(r["result"]) for r in rows))' "$OUT/rows.jsonl" "$1"
}
runtime() { [[ $1 == shell ]] && echo "$LABEL" || echo "$LABEL tauri-$1"; }
order() { python3 -I -c 'import random, sys; r = random.Random(f"{sys.argv[1]}-{sys.argv[2]}-{sys.argv[3]}"); a = sys.argv[4:]; r.shuffle(a); print(*a)' "${SEED:-1225}" "$LABEL" "$@"; }

for round in $(seq "${ROUNDS:-10}"); do
  for arm in $(order "$round" localhost-serial localhost-own shell); do
    if (( $(stalls "$(runtime "$arm")") >= 3 )); then echo "$LABEL $arm: three stalls, stopped"; continue; fi
    if [[ $arm == shell ]]; then
      ROUND=$round "$ROOT/lab/viewer-shell/android/run.sh" "$SBND" "$METADATA" "$LABEL"
    else
      ROUND=$round "$HERE/run.sh" "$SBND" "$METADATA" "$LABEL" "$arm"
    fi
  done
done
