#!/usr/bin/env bash
# The trial's visit on an iOS simulator, as android/visit.sh: idb gives the touches, in points.
# Usage: OUT=dir visit.sh APP. docs/app/evidence/valdi-trial.md §The visit
set -euo pipefail
APP=$1
OUT=${OUT:-out}
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$OUT"
RUNTIME=$(xcrun simctl list runtimes -j | python3 -c 'import json,sys; print([r["identifier"] for r in json.load(sys.stdin)["runtimes"] if r["platform"] == "iOS" and r["isAvailable"]][-1])')
TYPE=$(xcrun simctl list devicetypes -j | python3 -c 'import json,sys; print([d["identifier"] for d in json.load(sys.stdin)["devicetypes"] if d["name"].startswith("iPhone")][-1])')
UDID=$(xcrun simctl create trial "$TYPE" "$RUNTIME")
echo "runtime=$RUNTIME type=$TYPE" > "$OUT/device.txt"
xcrun simctl boot "$UDID"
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

step() { echo "$(date -u +%H:%M:%S) $*" >> "$OUT/steps.txt"; sleep "${PAUSE:-3}"; }
at() { idb ui describe-all --udid "$UDID" --json | python3 "$HERE/../at.py" ios "$@"; }
shot() { xcrun simctl io "$UDID" screenshot "$OUT/$1.png" > /dev/null 2>&1; }

shot 1-launched
read -r x0 y0 x1 y1 <<< "$(at drag --box)"
row=$(( (y0 + y1) / 2 ))
idb ui swipe --udid "$UDID" --duration 1.5 $(( x0 + 3 )) "$row" $(( x1 - 3 )) "$row"
step "dragged the slider $x0..$x1 at $row"
shot 2-dragged
read -r px py <<< "$(python3 "$HERE/../at.py" rows < "$DATA/Documents/trial/rows.jsonl")"
idb ui swipe --udid "$UDID" --duration 0.8 "$px" "$py" $(( px + 60 )) $(( py + 30 ))
step "dragged on the painter from $px,$py"
read -r tx ty <<< "$(at Remove)"
idb ui tap --udid "$UDID" "$tx" "$ty"
step "tapped Remove"
shot 3-removed
read -r tx ty <<< "$(at Add)"
idb ui tap --udid "$UDID" "$tx" "$ty"
step "tapped Add"
shot 4-added
read -r tx ty <<< "$(at Rotate)"
idb ui tap --udid "$UDID" "$tx" "$ty"
PAUSE=6 step "tapped Rotate"
shot 5-rotated
read -r tx ty <<< "$(at Rotate)"
idb ui tap --udid "$UDID" "$tx" "$ty"
PAUSE=6 step "tapped Rotate again"
shot 6-back
cp -R "$DATA/Documents/trial" "$OUT/"
ls "$OUT/trial"
