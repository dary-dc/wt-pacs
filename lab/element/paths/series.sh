#!/usr/bin/env bash
# Protocol C's series (docs/design/us-element.md §7.4 on claude/us-element): each set's exact HTJ2K series and its two
# views, 8-bit grey as 4:2:0 at Q 8, G 8 (`SET-e8`, every arm's) and G 16 (`SET-e16`, O-sw16's), into OUT as ID.sbnd and
# ID.metadata.json, what scripts/demo-pair.sh serves.
#
#   lab/element/paths/series.sh OUT [SET ...]    default every protocol set; BUILD=... as ingest/tools.sh, DATA as fetch_data.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
BUILD="${BUILD:-$ROOT/ingest/.build}"
DATA="${DATA:-$ROOT/lab/av1/data}"
PY="${PYTHON:-$ROOT/lab/av1/.venv/bin/python}"
OUT="$(mkdir -p "${1:?usage: lab/element/paths/series.sh OUT [SET ...]}" && cd "$1" && pwd)"
shift
SETS=("$@")
(( ${#SETS[@]} )) || SETS=(uscine_crc1 uscine_crc2 uscine_crc3 ustrus_1 usb_cine_long)
[[ -x "$BUILD/aom-3.15.1/bin/aomenc" && -f "$BUILD/payload/libdecode.so" ]] || BUILD="$BUILD" "$ROOT/ingest/tools.sh"
OUT="$DATA" "$ROOT/lab/av1/fetch_data.sh" "${SETS[@]}" >/dev/null
cargo build --release --quiet -p pack-series --manifest-path "$ROOT/Cargo.toml"

series() {  # SET ID [ingest_coded.py's options]
  local set=$1 id=$2
  shift 2
  [[ -f "$OUT/$id.sbnd" ]] && return
  rm -rf "${OUT:?}/$id"
  "$PY" "$ROOT/lab/av1/tools/ingest_coded.py" "$BUILD" "$DATA/$set" "$OUT/$id" --jobs "$(nproc)" "$@"
  "$ROOT/target/release/pack-series" --metadata "$OUT/$id/metadata.json" --frames "$OUT/$id" --output "$OUT/$id.sbnd" >/dev/null
  mv "$OUT/$id/metadata.json" "$OUT/$id.metadata.json"
  rm -rf "${OUT:?}/$id"
}

for set in "${SETS[@]}"; do
  series "$set" "$set" --codec htj2k
  for g in 8 16; do series "$set" "$set-e$g" --lossy 8 "$g" --grey8 420 --exact-series "$set"; done
done
