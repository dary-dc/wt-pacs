#!/usr/bin/env bash
# Telemetry against its parent, interleaved, on a synthetic series over loopback (headless Chromium): A and A2 = the
# parent checkout (A2 the noise floor); B = this checkout, the host offering no reports; K = the host offering them and
# the user's choice "don't send"; S = "send", its poll of the view every second running. Rows: arm round fill_ms first_ms; a run that reports no times, VOID.
#   lab/visit-report/fill.sh PARENT_CHECKOUT FRAMES ROUNDS > rows.tsv   (a Williams order of five arms, lab/order.mjs)
# docs/adr/telemetry-in-production.md §8
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PARENT="$(cd "$1" && pwd)"
FRAMES=$2
ROUNDS=$3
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
  local arm=$1 round=$2
  { case $arm in
    A|A2) (cd "$PARENT" && node client/viewer/check.mjs --series "$T/s.sbnd" --decoder htj2k) | grep -m1 "^series" | times ;;
    B) node client/viewer/check.mjs --series "$T/s.sbnd" --decoder htj2k --telemetry-choice none | grep -m1 "^series" | times ;;
    K) node client/viewer/check.mjs --series "$T/s.sbnd" --decoder htj2k --telemetry-choice keep | grep -m1 "^series" | times ;;
    S) node client/viewer/check.mjs --series "$T/s.sbnd" --decoder htj2k --telemetry-choice send | grep -m1 "^series" | times ;;
  esac || true; } | sed "s/^/$arm\t$round\t/"
}
for round in $(seq 1 "$ROUNDS"); do
  order=$(node --input-type=module -e "import { order } from './lab/order.mjs'; console.log(order(['A', 'A2', 'B', 'K', 'S'], $round).join(' '))")
  for arm in $order; do run "$arm" "$round"; done
done
