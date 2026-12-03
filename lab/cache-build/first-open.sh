#!/usr/bin/env bash
# The downloader's cache against its parent, interleaved, on a synthetic series over loopback (headless Chromium):
# A = the parent checkout, a first open; B = this checkout, a first open with an empty store; R = this checkout's
# reopen of a filled store (`check.mjs --tabs`, its third tab). Rows: arm round view fill_ms first_ms; a run that
# reports no times, VOID.
#   lab/cache-build/first-open.sh PARENT_CHECKOUT FRAMES ROUNDS > rows.tsv
# docs/client/evidence/cache-plan.md §11.15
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
  local arm=$1 round=$2 view=$3
  { case $arm in
    A) (cd "$PARENT" && node client/viewer/check.mjs --series "$T/s.sbnd" --decoder htj2k --view "$view") | grep -m1 "^series" | times ;;
    B) node client/viewer/check.mjs --series "$T/s.sbnd" --decoder htj2k --view "$view" | grep -m1 "^series" | times ;;
    R) node client/viewer/check.mjs --series "$T/s.sbnd" --decoder htj2k --view "$view" --tabs | grep -m1 "reopened," | times ;;
  esac || true; } | sed "s/^/$arm\t$round\t$view\t/"
}
for round in $(seq 1 "$ROUNDS"); do
  for view in page worker; do
    # A Williams order for three arms, rotated each round.
    case $((round % 3)) in
      0) order="A B R" ;;
      1) order="B R A" ;;
      2) order="R A B" ;;
    esac
    [[ $((round % 2)) -eq 0 ]] && order="$(echo $order | rev)"
    for arm in $order; do run "$arm" "$round" "$view"; done
  done
done
