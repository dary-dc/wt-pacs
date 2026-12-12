#!/usr/bin/env bash
# The demo's series: each set as its exact HTJ2K series, its level series and its AV1 views at Q 8 (DBT at G 1 and 8,
# the rest at G 8), into OUT as ID.sbnd and ID.metadata.json (and ID.mp4 for a view the element plays), what scripts/series-root.sh serves. A series the ingest
# or the id rule refuses, a view over AV1 level 5 that WebCodecs does not decode, and a pair the page would refuse
# (scripts/pair-check.mjs) are left out by name.
# docs/av1/payload-format.md §Optimal quality, §Depth cut; deploy/README.md §Several series.
#
#   scripts/demo-series.sh [OUT [SET ...]]    default OUT demo-series, every set below; BUILD=... as ingest/tools.sh
#   scripts/demo-series.sh --plan [SET ...]   each series as "ID exact|level|view Q G", or "ID refused: why"; makes nothing
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BUILD="${BUILD:-$ROOT/ingest/.build}"
DATA="${DATA:-$ROOT/lab/av1/data}"
PY="${PYTHON:-${VENV:-$ROOT/lab/av1/.venv}/bin/python}"
Q=8
plan_only=0
[[ ${1:-} == --plan ]] && { plan_only=1; shift; }
(( plan_only )) || { OUT="$(mkdir -p "${1:-demo-series}" && cd "${1:-demo-series}" && pwd)"; shift || true; }
SETS=("$@")
(( ${#SETS[@]} )) || SETS=(dbts_b1 dbts_c1 dbts_a1 dbts_a2 dbts_b_max usb_cine usb_cine_rgb uscine_crc1 uscine_crc2 uscine_crc3
  ustrus_1 usb_cine_long)

groups() { case $1 in dbts_*) echo 1 8 ;; *) echo 8 ;; esac; }

plan() {  # SET
  PYTHONPATH="$ROOT/ingest/coded-frames:$ROOT/lab/av1" "$PY" - "$DATA/$1" "$Q" $(groups "$1") <<'PY' |
import pathlib, sys, ingest, size
s, q = size.Set(pathlib.Path(sys.argv[1])), int(sys.argv[2])
print(s.name, "exact")
print(f"{s.name}-level", "level")
for g in map(int, sys.argv[3:]):
    id = f"{s.name}-q{q}-g{g}{'-cut' * ingest.cut(s)}"
    try:
        ingest.lossy_header(s, q, g)
        print(id, "view", q, g)
    except ingest.Refused as e:
        print(id, "refused:", e)
PY
  while read -r id what; do
    if (( ${#id} > 22 )); then echo "$id refused: an id is at most 22 characters (scripts/series-root.sh)"; else echo "$id $what"; fi
  done
}

if (( plan_only )); then
  for set in "${SETS[@]}"; do plan "$set"; done
  exit
fi

start=$SECONDS
[[ -x "$BUILD/aom-3.15.1/bin/aomenc" && -f "$BUILD/payload/libdecode.so" ]] || BUILD="$BUILD" "$ROOT/ingest/tools.sh"
OUT="$DATA" "$ROOT/lab/av1/fetch_data.sh" "${SETS[@]}"
cargo build --release --quiet -p pack-series --manifest-path "$ROOT/Cargo.toml"

# AV1 level 5's largest picture, in samples: past it no decoder promises a frame (docs/av1/series.md note 3).
LEVEL5=8912896
over_level5() { "$PY" -c 'import json, sys; m = json.load(open(sys.argv[1])); sys.exit(m["width"] * m["height"] <= int(sys.argv[2]))' "$1" "$LEVEL5"; }

ingest() {  # SET ID [ingest_coded.py's options]
  local set=$1 id=$2 t=$SECONDS
  shift 2
  rm -rf "${OUT:?}/$id"
  "$PY" "$ROOT/lab/av1/tools/ingest_coded.py" "$BUILD" "$DATA/$set" "$OUT/$id" --jobs "$(nproc)" "$@" >/dev/null
  if [[ " $* " == *" --lossy "* ]] && over_level5 "$OUT/$id/metadata.json" \
    && ! NODE_PATH="${NODE_PATH:-$(npm root -g)}" node "$ROOT/scripts/av1-webcodecs-check.mjs" "$OUT/$id" >&2; then
    echo "$id refused: WebCodecs does not decode it in headless Chromium" >>"$OUT/refused"
    rm -rf "${OUT:?}/$id"
    return
  fi
  "$ROOT/target/release/pack-series" --metadata "$OUT/$id/metadata.json" --frames "$OUT/$id" --output "$OUT/$id.sbnd" >/dev/null
  # Beside a view the element plays, its MP4, from the bundle's own frames (exit 3: not such a view): docs/design/us-element-play.md §8.
  [[ " $* " != *" --lossy "* ]] || node "$ROOT/ingest/coded-frames/mp4.mjs" "$OUT/$id.sbnd" "$OUT/$id/metadata.json" "$OUT/$id.mp4" >/dev/null 2>&1 || (( $? == 3 ))
  # Beside each exact series, its level series: client/README.md §Deliveries.
  [[ " $* " != *" htj2k "* ]] || node "$ROOT/scripts/level-series.mjs" "$OUT/$id" "$OUT/$id/metadata.json" "$OUT/$id-level" --pack "$ROOT/target/release/pack-series"
  mv "$OUT/$id/metadata.json" "$OUT/$id.metadata.json"
  rm -rf "${OUT:?}/$id"
  echo "$id $((SECONDS - t))" >>"$OUT/seconds"
}

rm -f "$OUT/seconds" "$OUT/refused"
for set in "${SETS[@]}"; do
  while read -r id what q g; do
    case $what in
      exact) ingest "$set" "$id" --codec htj2k ;;
      view) ingest "$set" "$id" --lossy "$q" "$g" --exact-series "$set" ;;
      refused:) echo "$id $what $q $g" >>"$OUT/refused" ;;
    esac
  done < <(plan "$set")
done
# A view the page would refuse to pair, or a bundle that is not its metadata's series, is left out, then what named it:
# docs/client/evidence/pair-check-place.md.
until refused=$(node "$ROOT/scripts/pair-check.mjs" "$OUT"); do
  [[ -n $refused ]] || exit 1
  while read -r id why; do
    echo "$id $why" >>"$OUT/refused"
    rm -f "$OUT/$id.sbnd" "$OUT/$id.metadata.json"
  done <<<"$refused"
done

printf '%-22s %14s %9s %6s\n' series bytes "of exact" s
for set in "${SETS[@]}"; do
  [[ -f "$OUT/$set.sbnd" ]] || continue
  exact=$(stat -c %s "$OUT/$set.sbnd")
  for id in $(plan "$set" | awk '$2 != "refused:" {print $1}'); do
    [[ -f "$OUT/$id.sbnd" ]] || continue
    awk -v id="$id" -v b="$(stat -c %s "$OUT/$id.sbnd")" -v e="$exact" -v s="$(awk -v id="$id" '$1 == id {print $2}' "$OUT/seconds")" \
      'BEGIN { printf "%-22s %14d %9.4f %6s\n", id, b, b / e, s }'
  done
done
[[ ! -s "$OUT/refused" ]] || { echo "left out:"; cat "$OUT/refused"; }
echo "$((SECONDS - start)) s in all on $(nproc) cores, $(uname -m), $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2 | sed 's/^ //')"
