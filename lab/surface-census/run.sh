#!/bin/bash
# The gate's viewer checks under page and worker coverage and an instrumented server. docs/surface-census.md §By running
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$ROOT"
OUT="${1:?usage: run.sh OUT_DIR}"; mkdir -p "$OUT/jscov" "$OUT/prof" "$OUT/wrap/release" "$OUT/grey/frames"
RUSTFLAGS="-C instrument-coverage" CARGO_TARGET_DIR="$ROOT/target/cov" LLVM_PROFILE_FILE=/dev/null cargo build -q --release -p series-server
cargo build -q --release -p pack-series
cp lab/surface-census/server-wrapper.sh "$OUT/wrap/release/series-server"; ln -sf "$ROOT/target/release/pack-series" "$OUT/wrap/release/pack-series"
for i in 000 001 002; do cp client/contract/frames/grey-16.j2c "$OUT/grey/frames/$i.htj2k"; done
d="$(cat client/contract/frames/grey-16.xxh3)"
printf '{"frameCount": 3, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT", "window": {"center": [30000], "width": [60000], "function": "LINEAR"}, "digests": {"algorithm": "xxh3-64", "frames": ["%s", "%s", "%s"]}}' "$d" "$d" "$d" >"$OUT/grey/metadata.json"
target/release/pack-series --metadata "$OUT/grey/metadata.json" --frames "$OUT/grey/frames" --output "$OUT/grey/grey.sbnd" >/dev/null
source client/contract/browser_env.sh; require_browser; require_vendor
export SURFACE_OUT="$OUT" SURFACE_ROOT="$ROOT" CARGO_TARGET_DIR="$OUT/wrap" COV_OUT="$OUT/jscov" CHROME_PATH
export REAL_NODE_PATH="$(npm root -g)" NODE_PATH="$ROOT/lab/surface-census/shim:$(npm root -g)"
G="$OUT/grey/grey.sbnd"
r() { echo "== $*"; timeout 600 "$@" >"$OUT/one.out" 2>&1; local e=$?; grep -v '^.tracing' "$OUT/one.out" | tail -1 | cut -c1-200; echo "exit $e"; pkill -TERM -f target/cov/release/series-server; sleep 1; }
for arm in --cine "--fill 0" "" --telemetry "--strip" "--strip --window v0" "--strip --fill 0" --phones "--cine --tabs"; do r node client/viewer/check.mjs --series "$G" --decoder htj2k --client ts $arm; done
for arm in --cine "--fill 0"; do WS=1 r node client/viewer/check.mjs --series "$G" --decoder htj2k --client ws $arm; done
for c in level-check finger-check series-check crafted; do r node client/viewer/$c.mjs; done
r node lab/page-open/stale-port.mjs
