#!/usr/bin/env bash
# The planner's check on the simulator visit.sh booted: launch it, keep its one line. Usage: OUT=dir planner.sh APP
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
xcrun simctl launch "$UDID" "$(/usr/libexec/PlistBuddy -c 'Print CFBundleIdentifier' "$1/Info.plist")" > /dev/null
sleep 10
xcrun simctl io "$UDID" screenshot "$OUT/planner.png" > /dev/null 2>&1
kill "$LOG"
cat "$OUT/planner.log"
grep -q "Rust want" "$OUT/planner.log"
