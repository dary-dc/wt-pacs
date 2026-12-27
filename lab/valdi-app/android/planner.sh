#!/usr/bin/env bash
# The planner's check on the booted emulator: launch it, keep its one line. Usage: OUT=dir planner.sh APK
set -euo pipefail
OUT=${OUT:-out}
[[ -f $1 ]] || { echo "not built" > "$OUT/planner.log"; exit 1; }
adb install -r "$1" > /dev/null
PKG=$(adb shell pm list packages | tr -d '\r' | sed -n 's/^package://p' | grep planner | head -1)
adb logcat -c
adb shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1 > /dev/null
sleep 10
adb exec-out screencap -p > "$OUT/planner.png"
adb logcat -d | grep -E "valdi-trial|AndroidRuntime|FATAL|ReferenceError|SyntaxError" > "$OUT/planner.log" || true
cat "$OUT/planner.log"
grep -q "Rust want" "$OUT/planner.log"
