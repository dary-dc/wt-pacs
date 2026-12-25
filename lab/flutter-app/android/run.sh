#!/usr/bin/env bash
# Every visit of docs/native/evidence/flutter-app.md on the booted emulator, each visit's files in OUT/<round>-<kind>/.
#   lab/flutter-app/android/run.sh SERIES.sbnd METADATA.json    adb and flutter on PATH; series-server built; the
#   template filled in (flutter create); the Rust library and its decoders in android/app/src/main/jniLibs/x86_64/
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-2}"
PKG=net.wtpacs.flutter_app
# The app's external files, which the shell reads and writes: a release package refuses run-as.
FILES=/sdcard/Android/data/$PKG/files

source "$HERE/../serve.sh"
trap 'kill "$SERVED" 2>/dev/null || true; adb shell svc wifi enable || true' EXIT
serve "$SBND" "$METADATA" "$OUT/host" 10.0.2.2
(cd "$HERE/.." && flutter build apk --release --target-platform android-x64 >"$OUT/flutter-build.log" 2>&1) || { tail -60 "$OUT/flutter-build.log"; exit 1; }
python3 -I "$ROOT/lab/devices/aligned_16k.py" "$HERE/../build/app/outputs/flutter-apk/app-release.apk"
adb install -r "$HERE/../build/app/outputs/flutter-apk/app-release.apk" >/dev/null

has() { [[ "$(adb shell "test -e $FILES/$1 && echo yes" 2>/dev/null | tr -d '\r')" == yes ]]; }
wait_for() {
  for _ in $(seq "$2"); do has "$1" && return 0; sleep 1; done
  return 1
}
default_network() { adb shell dumpsys connectivity | grep -m1 -oE 'Active default network: [0-9]+' || true; }

visit() {
  local round=$1 kind=$2 dir="$OUT/$1-$2"
  mkdir -p "$dir"
  adb shell am force-stop "$PKG"
  adb shell pm clear "$PKG" >/dev/null
  adb shell svc wifi enable
  sleep 5
  adb shell "am start -W -n $PKG/.MainActivity --es visit $kind" >/dev/null
  if [[ $kind == change ]]; then
    if wait_for ready-change.json 180; then
      echo "$(date -u +%T.%N) before: $(default_network)" >>"$dir/switch.log"
      adb shell svc wifi disable
      echo "$(date -u +%T.%N) wifi disabled: $(default_network)" >>"$dir/switch.log"
      adb shell touch "$FILES/go"
      sleep 20
      echo "$(date -u +%T.%N) before enable: $(default_network)" >>"$dir/switch.log"
      adb shell svc wifi enable
      echo "$(date -u +%T.%N) wifi enabled: $(default_network)" >>"$dir/switch.log"
    else
      echo "no ready-change within 180 s" >>"$dir/switch.log"
    fi
  fi
  wait_for "done-$kind.json" 900 || echo "no done-$kind.json within 900 s" >>"$dir/timeout.txt"
  adb exec-out screencap -p >"$dir/screen.png"
  for f in "$kind.json" first.rgba first.samples jump.rgba jump.samples scroll.rgba scroll.samples; do
    has "$f" && adb exec-out cat "$FILES/$f" >"$dir/$f"
  done
  timeout 30 adb logcat -d -s flutter:V AndroidRuntime:E >"$dir/logcat.txt" 2>&1 || true
  echo "round $round $kind: $(head -c 300 "$dir/$kind.json" 2>/dev/null || echo none)"
}

for round in $(seq "$ROUNDS"); do
  visit "$round" plain
  visit "$round" change
done
