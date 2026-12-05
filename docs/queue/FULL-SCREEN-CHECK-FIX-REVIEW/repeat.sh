#!/usr/bin/env bash
# bash repeat.sh <runs> <busy cores> <log>, from the product's root: client/viewer/check.mjs --phones on the gate's
# 3-frame grey series (as client/viewer/run_check.sh makes it), <runs> times, <busy cores> `yes` loops beside it.
set -euo pipefail
runs=$1 busy=$2 log=$3
source client/contract/browser_env.sh
require_browser
T="$(mktemp -d)"
pids=()
trap 'kill "${pids[@]}" 2>/dev/null || true; rm -rf "$T"' EXIT
mkdir "$T/frames"
for i in 000 001 002; do cp client/contract/frames/grey-16.j2c "$T/frames/$i.htj2k"; done
d="$(cat client/contract/frames/grey-16.xxh3)"
cat >"$T/metadata.json" <<JSON
{"frameCount": 3, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
 "window": {"center": [30000], "width": [60000], "function": "LINEAR"},
 "digests": {"algorithm": "xxh3-64", "frames": ["$d", "$d", "$d"]}}
JSON
"${CARGO_TARGET_DIR:-target}/release/pack-series" --metadata "$T/metadata.json" --frames "$T/frames" --output "$T/grey.sbnd" >/dev/null
for _ in $(seq "$busy"); do yes >/dev/null & pids+=($!); done
echo "# $(git rev-parse --short HEAD), $runs runs, $busy busy cores, $(date -u '+%Y-%m-%d %H:%M UTC')" >>"$log"
for n in $(seq "$runs"); do
  start=$SECONDS
  if out="$(node client/viewer/check.mjs --series "$T/grey.sbnd" --decoder htj2k --phones 2>&1)"; then
    echo "run $n pass $((SECONDS - start)) s" >>"$log"
  else
    echo "run $n FAIL $((SECONDS - start)) s" >>"$log"
    { grep -E '^FAIL|Error|Timeout' <<<"$out" || tail -5 <<<"$out"; } | sed 's/^/  /' >>"$log"
    printf '%s\n' "$out" >"${log%.log}-run$n-$(date -u +%H%M%S).txt"
  fi
done
