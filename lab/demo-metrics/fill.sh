#!/usr/bin/env bash
# The metrics panel against its parent, interleaved, on a synthetic series over loopback (headless Chromium): A and
# A2 = the parent checkout (A2 the noise floor); B = this checkout, `?metrics=1` off; M = on. Rows: arm round view
# fill_ms first_ms; a run that reports no times, VOID.
#   [WINDOW=v0 VIEWS=worker] lab/demo-metrics/fill.sh PARENT_CHECKOUT FRAMES ROUNDS > rows.tsv   (every arm's `--window`; v0 is the worker's)
# docs/lines/client.md, DEMO-METRICS
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PARENT="$(cd "$1" && pwd)"
FRAMES=$2
ROUNDS=$3
WIN=(${WINDOW:+--window "$WINDOW"})
cd "$ROOT"
source client/contract/browser_env.sh
require_browser
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$ROOT/target}"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
mkdir "$T/frames"
d="$(cat client/contract/frames/grey-16.xxh3)"
digests=""
for i in $(seq 0 $((FRAMES - 1))); do
  cp client/contract/frames/grey-16.j2c "$T/frames/$(printf %03d "$i").htj2k"
  digests+="${digests:+, }\"$d\""
done
cat >"$T/metadata.json" <<JSON
{"frameCount": $FRAMES, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
 "window": {"center": [30000], "width": [60000], "function": "LINEAR"},
 "digests": {"algorithm": "xxh3-64", "frames": [$digests]}}
JSON
"$CARGO_TARGET_DIR/release/pack-series" --metadata "$T/metadata.json" --frames "$T/frames" --output "$T/s.sbnd" >/dev/null

# One summary line's fill and first picture, in ms.
times() { sed -n 's/.*fill \([0-9]*\) ms, first exact on screen \([0-9]*\) ms.*/\1\t\2/p' | grep . || printf 'VOID\tVOID\n'; }
run() {
  local arm=$1 round=$2 view=$3
  { case $arm in
    A|A2) (cd "$PARENT" && node client/viewer/check.mjs --series "$T/s.sbnd" --decoder htj2k --view "$view" "${WIN[@]}") | grep -m1 "^series" | times ;;
    B) node client/viewer/check.mjs --series "$T/s.sbnd" --decoder htj2k --view "$view" "${WIN[@]}" | grep -m1 "^series" | times ;;
    M) node client/viewer/check.mjs --series "$T/s.sbnd" --decoder htj2k --view "$view" "${WIN[@]}" --metrics | grep -m1 "^series" | times ;;
  esac || true; } | sed "s/^/$arm\t$round\t$view\t/"
}
for round in $(seq 1 "$ROUNDS"); do
  for view in ${VIEWS:-page worker}; do
    # A Williams order for four arms, a row a round.
    case $((round % 4)) in
      1) order="A A2 M B" ;;
      2) order="A2 B A M" ;;
      3) order="B M A2 A" ;;
      0) order="M A B A2" ;;
    esac
    for arm in $order; do run "$arm" "$round" "$view"; done
  done
done
