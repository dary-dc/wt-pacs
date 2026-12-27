#!/usr/bin/env bash
# The planner's check on the simulator visit.sh booted: launch it, read the line it writes to its files. Usage: OUT=dir planner.sh APP
set -euo pipefail
OUT=${OUT:-out}
HERE=$(cd "$(dirname "$0")" && pwd)
[[ -d $1 ]] || { echo "not built" > "$OUT/planner.log"; exit 1; }
UDID=$("$HERE/simulator.sh")
xcrun simctl boot "$UDID" 2> /dev/null || true
xcrun simctl bootstatus "$UDID" -b > /dev/null
xcrun simctl install "$UDID" "$1"
xcrun simctl spawn "$UDID" log stream --style compact --predicate 'eventMessage CONTAINS "valdi-trial" OR eventMessage CONTAINS "Error"' > "$OUT/planner.log" 2>&1 &
LOG=$!
BUNDLE=$(/usr/libexec/PlistBuddy -c 'Print CFBundleIdentifier' "$1/Info.plist")
xcrun simctl launch "$UDID" "$BUNDLE" > /dev/null
sleep 10
xcrun simctl io "$UDID" screenshot "$OUT/planner.png" > /dev/null 2>&1
kill "$LOG"
cat "$OUT/planner.log"
cp "$(xcrun simctl get_app_container "$UDID" "$BUNDLE" data)/Documents/planner.txt" "$OUT/planner.txt"
cat "$OUT/planner.txt"
grep -q "Rust want" "$OUT/planner.txt"
