#!/usr/bin/env bash
# POLICER-CAUSE's rig, as BBR-FILTER-FIX's: one server (this branch, log.patch, telemetry + lab-levers + lab-classify), this branch's client and fixtures.
#   R=<scratch> A=<commit> bash lab/bbr-filter/build-rig.sh     then lab/bbr-filter/run.mjs with BIN=$R/tgt/release/series-server
set -euxo pipefail
R=${R:?a scratch directory}; A=${A:?this branch at its commit}; REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
cd "$REPO"
[[ -d $R/srv ]] || { git worktree add -f --detach "$R/srv" "$A"; git -C "$R/srv" apply lab/ranked-deep-cause/log.patch; }
(cd "$R/srv" && CARGO_TARGET_DIR=$R/tgt cargo build --release --quiet -p series-server --features lab-levers,telemetry,lab-classify)
rustup target add wasm32-unknown-unknown
command -v wasm-pack || cargo install --quiet wasm-pack
command -v meson || pip install -q meson
[[ -d $R/client ]] || git worktree add -f --detach "$R/client" "$A"
cd "$R/client"
bash client/transport/wasm/build.sh >/dev/null && ./server/scripts/gen_dev_cert.sh
bash client/decode/wasm/fetch_openjph.sh && bash client/decode/wasm/fetch_xxh3.sh
# Fixtures: demo-series.sh's ingest() for dbts_b1 and dbts_b1-q8-g8 only, as lab/ranked-adopt/build-rig.sh.
BUILD=$R/ingest-build; DATA=$R/av1-data; OUT=$R/demo-series; mkdir -p "$OUT" "$DATA"
[[ -x "$BUILD/aom-3.15.1/bin/aomenc" && -f "$BUILD/payload/libdecode.so" ]] || BUILD="$BUILD" ingest/tools.sh
OUT="$DATA" lab/av1/fetch_data.sh dbts_b1
cargo build --release --quiet -p pack-series
PY=lab/av1/.venv/bin/python
"$PY" -m pip install -q -r ingest/requirements.txt || true
for spec in "dbts_b1 --codec htj2k" "dbts_b1-q8-g8 --lossy 8 8 --exact-series dbts_b1"; do
  set -- $spec; id=$1; shift
  rm -rf "$OUT/$id"
  "$PY" lab/av1/tools/ingest_coded.py "$BUILD" "$DATA/dbts_b1" "$OUT/$id" --jobs "$(nproc)" "$@" >/dev/null
  target/release/pack-series --metadata "$OUT/$id/metadata.json" --frames "$OUT/$id" --output "$OUT/$id.sbnd" >/dev/null
  mv "$OUT/$id/metadata.json" "$OUT/$id.metadata.json"; rm -rf "${OUT:?}/$id"
done
echo BUILD DONE
