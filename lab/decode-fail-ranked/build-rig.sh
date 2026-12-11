#!/usr/bin/env bash
# The relay intervention's rig for DECODE-FAIL-RANKED-FIX-REVIEW: client trees (before any fix, the fix), the server of arm AB, the fixtures.
#   R=<scratch> bash lab/decode-fail-ranked/build-rig.sh     then run.sh with ON_TREE=$R/won OFF_TREE=$R/fx AF_BIN=$R/tgt/target/release/series-server DIR=$R/demo-series
set -euxo pipefail
R=${R:?a scratch directory}; REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
cd "$REPO"
[[ -d $R/won ]] || git worktree add -f "$R/won" f4590fb47
[[ -d $R/fx ]] || git worktree add -f "$R/fx" 0a2d2bd86
[[ -d $R/tgt ]] || { git worktree add -f "$R/tgt" 83d56fb8c; git -C "$R/tgt" apply "$R/fx/lab/ranked-deep-cause/log.patch"; }
(cd "$R/tgt" && cargo build --release --quiet -p series-server)
rustup target add wasm32-unknown-unknown
command -v wasm-pack || cargo install --quiet wasm-pack
command -v meson || pip install -q meson
for t in won fx; do
  (cd "$R/$t" && bash client/transport/wasm/build.sh >/dev/null && ./server/scripts/gen_dev_cert.sh \
    && bash client/decode/wasm/fetch_openjph.sh && bash client/decode/wasm/fetch_xxh3.sh)
done
# Fixtures: demo-series.sh's ingest() for dbts_b1 and dbts_b1-q8-g8 only.
cd "$R/fx"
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
ls -l "$OUT"
echo BUILD DONE
