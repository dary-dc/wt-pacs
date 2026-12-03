#!/usr/bin/env bash
# The feel round's series into demo-series/: dbts_b1 exact, its level series, its views at Q 8 G 1 and G 8 (scripts/demo-series.sh),
# and its view at Q 24 G 16. docs/phone-rows/view-feel.md
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
OUT="${1:-$ROOT/demo-series}"
BUILD="${BUILD:-$ROOT/ingest/.build}"
PY="${PYTHON:-$ROOT/lab/av1/.venv/bin/python}"
"$ROOT/scripts/demo-series.sh" "$OUT" dbts_b1
id=dbts_b1-q24-g16
"$PY" "$ROOT/lab/av1/tools/ingest_coded.py" "$BUILD" "$ROOT/lab/av1/data/dbts_b1" "$OUT/$id" --jobs "$(nproc)" --lossy 24 16 --exact-series dbts_b1 >/dev/null
"$ROOT/target/release/pack-series" --metadata "$OUT/$id/metadata.json" --frames "$OUT/$id" --output "$OUT/$id.sbnd" >/dev/null
mv "$OUT/$id/metadata.json" "$OUT/$id.metadata.json"
rm -rf "${OUT:?}/$id"
for f in dbts_b1 dbts_b1-q8-g1 dbts_b1-q8-g8 "$id"; do printf '%-18s %11d\n' "$f" "$(stat -c %s "$OUT/$f.sbnd")"; done
