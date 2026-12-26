#!/usr/bin/env bash
# The trial's visit on an iOS simulator, as android/visit.sh: idb gives the touches, in points.
# Usage: OUT=dir visit.sh APP. docs/app/evidence/valdi-trial.md §The visit
set -euo pipefail
APP=$1
OUT=${OUT:-out}
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$OUT"
UDID=$("$HERE/simulator.sh")
xcrun simctl list devices -j | python3 -c "import json,sys; print([(k, d['name']) for k, v in json.load(sys.stdin)['devices'].items() for d in v if d['udid'] == '$UDID'])" > "$OUT/device.txt"
xcrun simctl boot "$UDID" 2> /dev/null || true
xcrun simctl bootstatus "$UDID" -b > /dev/null
xcrun simctl install "$UDID" "$APP"
BUNDLE=$(/usr/libexec/PlistBuddy -c 'Print CFBundleIdentifier' "$APP/Info.plist")
idb_companion --udid "$UDID" > "$OUT/idb.log" 2>&1 &
sleep 5
idb connect localhost 10882 > /dev/null 2>&1 || idb connect "$UDID" > /dev/null
xcrun simctl spawn "$UDID" log stream --style compact --predicate 'eventMessage CONTAINS "valdi-trial"' > "$OUT/script.log" 2>&1 &
xcrun simctl launch "$UDID" "$BUNDLE" > /dev/null
sleep 12
DATA=$(xcrun simctl get_app_container "$UDID" "$BUNDLE" data)
trap 'cp -R "$DATA/Documents/trial" "$OUT/" || true' EXIT

step() { echo "$(date -u +%H:%M:%S) $*" >> "$OUT/steps.txt"; sleep "${PAUSE:-3}"; }
at() {
  for _ in 1 2 3 4 5; do
    idb ui describe-all --udid "$UDID" --json > "$OUT/ui.json" 2>> "$OUT/idb.log" && python3 "$HERE/../at.py" ios "$@" < "$OUT/ui.json" && return
    sleep 2
  done
  return 1
}
shot() { xcrun simctl io "$UDID" screenshot "$OUT/$1.png" > /dev/null 2>&1; }

shot 1-launched
v=$(at drag --box); read -r x0 y0 x1 y1 <<< "$v"
row=$(( (y0 + y1) / 2 ))
idb ui swipe --udid "$UDID" --duration 1.5 $(( x0 + 3 )) "$row" $(( x1 - 3 )) "$row"
step "dragged the slider $x0..$x1 at $row"
shot 2-dragged
read -r px py <<< "$(python3 "$HERE/../at.py" rows < "$DATA/Documents/trial/rows.jsonl")"
idb ui swipe --udid "$UDID" --duration 0.8 "$px" "$py" $(( px + 60 )) $(( py + 30 ))
step "dragged on the painter from $px,$py"
v=$(at Remove); read -r tx ty <<< "$v"
idb ui tap --udid "$UDID" "$tx" "$ty"
step "tapped Remove"
shot 3-removed
v=$(at Add); read -r tx ty <<< "$v"
idb ui tap --udid "$UDID" "$tx" "$ty"
step "tapped Add"
shot 4-added
v=$(at Rotate); read -r tx ty <<< "$v"
idb ui tap --udid "$UDID" "$tx" "$ty"
PAUSE=6 step "tapped Rotate"
shot 5-rotated
v=$(at Rotate); read -r tx ty <<< "$v"
idb ui tap --udid "$UDID" "$tx" "$ty"
PAUSE=6 step "tapped Rotate again"
shot 6-back
