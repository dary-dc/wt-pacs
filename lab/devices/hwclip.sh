#!/usr/bin/env bash
# Protocol A's clip probe, from any state: docs/design/us-element.md §5 on claude/us-element. lab/devices/README.md §The clip probe
#   lab/devices/hwclip.sh phone CLIP...   the phone over adb: each clip's rounds, its log and temperatures, the rows
#   lab/devices/hwclip.sh dry [CLIP...]   headless Chromium, software only: the page, the rows, ?mutate and V's chroma checked
# BUILD the ingest's coders (ingest/tools.sh), DATA the fetched sets, ROUNDS (8), OUT (target/hwclip-phone or -dry).
set -euo pipefail
cd "$(dirname "$0")/../.."
usage() { sed -n '3,4s/^# *//p' "$0"; exit 2; }
device=${1:-}
[[ $device == phone || $device == dry ]] || usage
shift
[[ $device == dry && $# -eq 0 ]] && set -- uscine_crc1
[[ $# -gt 0 ]] || usage
# tools.sh builds dav1d with meson, which takes only an absolute prefix.
BUILD=$(mkdir -p "${BUILD:-ingest/.build}" && cd "${BUILD:-ingest/.build}" && pwd)
DATA=${DATA:-target/data}
OUT=${OUT:-target/hwclip-$device}
[[ -x $BUILD/aom-3.15.1/bin/aomenc && -f $BUILD/payload/libdecode.so ]] || BUILD=$BUILD ingest/tools.sh
python3 lab/av1/fetch_data.py lab/av1/data.json "$DATA" "$@"
python3 lab/devices/hwclip.py forms "$BUILD" "$DATA" "$OUT/forms" "$@"
probe() { python3 lab/devices/hwclip.py run "$device" "$OUT/$1" "$OUT/forms" "$DATA" "${@:3}" --rounds "$2" --query "$query" && python3 lab/devices/hwclip.py read "$OUT/$1" --expect "$expect"; }

# The dry run stands no-preference in for the hardware arm, so the controls judge frames on both arms there too.
stand=$([[ $device == dry ]] && echo "&hardware=no-preference" || true)
echo "?readback=rgba first: every software L frame read as RGBA must be exact before a hardware RGB frame counts"
query="readback=rgba$stand" expect=rgba probe rgba 1 "$1"
echo "?mutate=plane: every judged frame, on both arms, must read not exact before the run counts"
query="mutate=plane$stand" expect=plane probe mutate 1 "$1"
if [[ $device == dry ]]; then
  query="mutate=chroma&hardware=no-preference" expect=chroma probe chroma 1 "$1"
  query=hardware=no-preference expect=software probe software 2 "$@"
  query= expect=phone probe run 1 "$@"
  echo "dry run green: software only, no device; the run's summary in $OUT/run/summary.json"
  exit
fi
cat <<'TEXT'
The phone: charging, unlocked, power saving off, Do Not Disturb on, nothing else open; the screen stays on while plugged in.
TEXT
read -rp "Enter starts the rounds; leave the phone alone until the page says done: "
query= expect=phone probe run "${ROUNDS:-8}" "$@"
echo "rows, the device log and the summary in $OUT/run"
