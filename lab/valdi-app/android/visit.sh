#!/usr/bin/env bash
# The trial's visit on a booted emulator: launch, drag the slider, touch the painter, remove and add it, rotate and back.
# Usage: OUT=dir visit.sh APK. docs/app/evidence/valdi-trial.md §The visit
set -euo pipefail
APK=$1
OUT=${OUT:-out}
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$OUT"
adb install -r "$APK" > /dev/null
PKG=$(adb shell pm list packages | tr -d '\r' | sed -n 's/^package://p' | grep valdi_trial | head -1)
adb shell run-as "$PKG" rm -rf files/trial
adb logcat -c
adb shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1 > /dev/null
sleep 12
keep() {
  adb shell run-as "$PKG" tar -cf - -C files trial | tar -xf - -C "$OUT" || true
  adb logcat -d | grep -E "valdi-trial|AndroidRuntime|FATAL" > "$OUT/script.log" || true
}
trap keep EXIT

step() { echo "$(date -u +%H:%M:%S) $*" >> "$OUT/steps.txt"; sleep "${PAUSE:-3}"; }
# The centre of the node whose text is $1, or of its parent with --parent, from a fresh accessibility dump.
at() {
  adb shell uiautomator dump /sdcard/ui.xml > /dev/null && adb shell cat /sdcard/ui.xml > "$OUT/ui.xml"
  python3 "$HERE/../at.py" android "$@" < "$OUT/ui.xml"
}

adb exec-out screencap -p > "$OUT/1-launched.png"
read -r x0 y0 x1 y1 <<< "$(at drag --box)"
row=$(( (y0 + y1) / 2 ))
adb shell input swipe $(( x0 + 5 )) "$row" $(( x1 - 5 )) "$row" 1500
step "dragged the slider $x0..$x1 at $row"
adb exec-out screencap -p > "$OUT/2-dragged.png"
read -r px py <<< "$(adb shell run-as "$PKG" cat files/trial/rows.jsonl | python3 "$HERE/../at.py" rows)"
adb shell input swipe "$px" "$py" $(( px + 200 )) $(( py + 100 )) 800
step "dragged on the painter from $px,$py"
read -r tx ty <<< "$(at Remove)"
adb shell input tap "$tx" "$ty"
step "tapped Remove"
adb exec-out screencap -p > "$OUT/3-removed.png"
read -r tx ty <<< "$(at Add)"
adb shell input tap "$tx" "$ty"
step "tapped Add"
adb exec-out screencap -p > "$OUT/4-added.png"
read -r tx ty <<< "$(at Rotate)"
adb shell input tap "$tx" "$ty"
PAUSE=6 step "tapped Rotate"
adb exec-out screencap -p > "$OUT/5-rotated.png"
read -r tx ty <<< "$(at Rotate)"
adb shell input tap "$tx" "$ty"
PAUSE=6 step "tapped Rotate again"
adb exec-out screencap -p > "$OUT/6-back.png"
