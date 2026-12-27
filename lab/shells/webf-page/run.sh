#!/usr/bin/env bash
# The pages of lib/main.dart once on the booted Android emulator or a new iOS simulator, the app's files in OUT/.
#   lab/shells/webf-page/run.sh android OUT       flutter on PATH; stage.sh run and the template filled in (flutter create)
#   lab/shells/webf-page/run.sh ios OUT RUNTIME   RUNTIME as simctl names it, e.g. iOS-18-6
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PLATFORM=$1
OUT="$(mkdir -p "$2" && cd "$2" && pwd)"
DEVICE= CONSOLE=

python3 "$HERE/serve.py" "$HERE" >"$OUT/serve.log" 2>&1 &
SERVED=$!
trap 'kill "$SERVED" $CONSOLE 2>/dev/null || true; [[ -z $DEVICE ]] || xcrun simctl delete "$DEVICE" || true' EXIT

wait_done() {
  for _ in $(seq 600); do "$@" && return 0; sleep 1; done
  echo "no done within 600 s" >"$OUT/timeout.txt"
}

cd "$HERE"
if [[ $PLATFORM == android ]]; then
  ID=net.wtpacs.webf_page
  flutter build apk --debug --target-platform android-x64 >"$OUT/flutter-build.log" 2>&1 || { tail -60 "$OUT/flutter-build.log"; exit 1; }
  adb install -r build/app/outputs/flutter-apk/app-debug.apk >/dev/null
  adb logcat -c
  adb shell am start -W -n "$ID/.MainActivity" >/dev/null
  files="/sdcard/Android/data/$ID/files/trial"
  scale=$(adb shell wm density | awk -F': ' 'END { printf "%.3f", $2 / 160 }')
  for origin in assets http; do
    for _ in $(seq 300); do adb shell cat "$files/log.jsonl" 2>/dev/null | grep -q "\"probe-$origin\".*area Offset" && break; sleep 0.5; done
    sleep 1
    for y in 420 680; do
      echo "probe-$origin: adb swipe at y $y, scale $scale" >>"$OUT/swipes.txt"
      adb shell input swipe $(awk -v s="$scale" -v y="$y" 'BEGIN { printf "%d %d %d %d", 80 * s, y * s, 260 * s, y * s }') 300
    done
  done
  wait_done adb shell test -e "$files/done"
  adb exec-out screencap -p >"$OUT/screen.png"
  adb pull "$files/." "$OUT/" >/dev/null
  adb logcat -d >"$OUT/logcat.txt"
else
  ID=net.wtpacs.webfPage
  flutter build ios --simulator --debug >"$OUT/flutter-build.log" 2>&1 || { tail -60 "$OUT/flutter-build.log"; exit 1; }
  DEVICE=$(xcrun simctl create webf-page "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$3")
  xcrun simctl boot "$DEVICE"
  xcrun simctl bootstatus "$DEVICE" -b >/dev/null
  xcrun simctl install "$DEVICE" build/ios/iphonesimulator/Runner.app
  xcrun simctl launch --console-pty "$DEVICE" "$ID" >"$OUT/console.txt" 2>&1 &
  CONSOLE=$!
  sleep 5
  files="$(xcrun simctl get_app_container "$DEVICE" "$ID" data)/Documents/trial"
  wait_done test -e "$files/done"
  xcrun simctl io "$DEVICE" screenshot "$OUT/screen.png" >/dev/null 2>&1 || true
  cp -R "$files/." "$OUT/"
fi
grep -c . "$OUT/log.jsonl" || true
