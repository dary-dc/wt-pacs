#!/usr/bin/env bash
# The round in headless Chromium against the real viewer and servers on a synthetic 10-bit pair (64×48, 20 frames,
# Q 8 G 8): round.py drives it, adb is a fake on PATH, no phone. Needs ingest/tools.sh's build and its Python.
# --plan: round_plan.mjs's whole round in quick mode instead of the claims of round_headless.mjs; --round2: PHONE-ROUND-2's
# cells 3, W and M at the round's cine, --fresh-chrome on; --desktop: cell D through desktop_adb.sh (docs/phone-rows/round-2.md);
# --static: cell 1 from static HTTPS (make_static_bench.sh, static_bench_dry.mjs).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
PY="${PYTHON:-python3}"
BUILD="${BUILD:-$ROOT/ingest/.build}"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
cargo build -q --release -p series-server -p pack-series
"$PY" - "$T/set" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, "ingest/coded-frames")
import lossy_test
lossy_test.write_set(Path(sys.argv[1]), lossy_test.source(10), 10)
PY
pack() {  # ID [ingest_coded.py's options]
  local id=$1
  shift
  "$PY" lab/av1/tools/ingest_coded.py "$BUILD" "$T/set" "$T/$id" --jobs 2 "$@" >/dev/null
  target/release/pack-series --metadata "$T/$id/metadata.json" --frames "$T/$id" --output "$T/$id.sbnd" >/dev/null
  cp "$T/$id/metadata.json" "$T/$id.metadata.json"
}
pack synth --codec htj2k
pack synth-q8-g8 --lossy 8 8 --exact-series synth
server/scripts/gen_dev_cert.sh --if-needed >/dev/null
case ${1:-} in
  --plan) node lab/devices/round_plan_headless.mjs "$T" ;;
  --round2) node lab/devices/round_plan_headless.mjs "$T" round2 ;;
  --desktop) node lab/devices/round_plan_headless.mjs "$T" desktop ;;
  --static) lab/devices/make_static_bench.sh "$T/static" "$T/synth.sbnd" "$T/synth-q8-g8.sbnd" && node lab/devices/static_bench_dry.mjs "$T/static" ;;
  *) node lab/devices/round_headless.mjs "$T" ;;
esac
