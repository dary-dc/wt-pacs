#!/usr/bin/env bash
# The run's bytes: dbts_b1 coded HTJ2K lossless through the product's ingest, bundled for the series-server, and the
# same envelopes in one file for the HTTP arms. docs/transport/evidence/exact-frames-under-loss.md §9.
#
#   lab/htj2k-transports/fixture.sh OUT     DATA= (lab/av1/data) BUILD= (ingest/.build) CARGO_TARGET_DIR= (target)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="${1:?usage: fixture.sh OUT}"
DATA="${DATA:-$ROOT/lab/av1/data}"
BUILD="${BUILD:-$ROOT/ingest/.build}"
PY="$ROOT/lab/av1/.venv/bin/python"

OUT="$DATA" "$ROOT/lab/av1/fetch_data.sh" dbts_b1
BUILD="$BUILD" "$ROOT/ingest/tools.sh" >/dev/null
cargo build -q --release --manifest-path "$ROOT/Cargo.toml" -p pack-series
PACK="${CARGO_TARGET_DIR:-$ROOT/target}/release/pack-series"

rm -rf "$OUT/coded" && mkdir -p "$OUT"
"$PY" "$ROOT/lab/av1/tools/ingest_coded.py" "$BUILD" "$DATA/dbts_b1" "$OUT/coded" --codec htj2k
"$PACK" --metadata "$OUT/coded/metadata.json" --frames "$OUT/coded" --output "$OUT/series.sbnd"
cp "$OUT/coded/metadata.json" "$OUT/metadata.json"
"$PY" -I "$ROOT/lab/htj2k-transports/series_bin.py" "$OUT"
rm -rf "$OUT/coded"
ls -l "$OUT"
