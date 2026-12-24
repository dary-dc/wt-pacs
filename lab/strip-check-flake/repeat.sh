#!/usr/bin/env bash
# usage: SERIES_DIR=<dir> repeat.sh <runs> <rows.tsv> <label>: the on-demand --strip arm of client/viewer/run_check.sh, repeated
set -uo pipefail
cd "$(git rev-parse --show-toplevel)"
source client/contract/browser_env.sh
require_browser
T=${SERIES_DIR:?}; mkdir -p $T/frames
for i in 000 001 002; do cp client/contract/frames/grey-16.j2c "$T/frames/$i.htj2k"; done
d="$(cat client/contract/frames/grey-16.xxh3)"
cat >"$T/metadata.json" <<JSON
{"frameCount": 3, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
 "window": {"center": [30000], "width": [60000], "function": "LINEAR"},
 "digests": {"algorithm": "xxh3-64", "frames": ["$d", "$d", "$d"]}}
JSON
target/release/pack-series --metadata "$T/metadata.json" --frames "$T/frames" --output "$T/grey.sbnd" >/dev/null
for k in $(seq 1 "$1"); do
  out="$(node client/viewer/check.mjs --series "$T/grey.sbnd" --decoder htj2k --strip --preset on-demand 2>&1)"; rc=$?
  f="$(grep -m1 'FAIL' <<<"$out" | tr '\t' ' ')"
  printf '%s\t%s\t%s\t%s\t%s\n' "$3" "$k" "$(date -u +%H:%M:%S)" "$rc" "$f" >>"$2"
done
