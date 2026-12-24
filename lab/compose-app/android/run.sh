#!/usr/bin/env bash
# Every visit of docs/native/evidence/compose-app.md on the booted emulator, each visit's files in OUT/<round>-<kind>/.
#   lab/compose-app/android/run.sh SERIES.sbnd METADATA.json APK    adb on PATH; series-server built
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2 APK=$3
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-2}"
PKG=net.wtpacs.composeapp

source "$HERE/../serve.sh"
trap 'kill "$SERVED" 2>/dev/null || true; adb shell svc wifi enable || true' EXIT
serve "$SBND" "$METADATA" "$OUT" 10.0.2.2
adb install -r "$APK" >/dev/null
# The first run's screenshots were under the system's "isn't responding" dialog: hidden from the rerun on.
adb shell settings put global hide_error_dialogs 1

has() { [[ "$(adb shell "run-as $PKG test -e files/$1 && echo yes" 2>/dev/null | tr -d '\r')" == yes ]]; }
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
  adb shell "run-as $PKG mkdir -p files"
  adb shell "run-as $PKG sh -c 'cat > files/visit.json'" <"$OUT/visit.json"
  adb logcat -c || true
  adb shell "am start -W -n $PKG/.MainActivity --es visit $kind" >/dev/null
  if [[ $kind == change ]]; then
    if wait_for ready-change.json 180; then
      echo "$(date -u +%T.%N) before: $(default_network)" >>"$dir/switch.log"
      adb shell svc wifi disable
      echo "$(date -u +%T.%N) wifi disabled: $(default_network)" >>"$dir/switch.log"
      adb shell run-as "$PKG" touch files/go
      sleep 20
      echo "$(date -u +%T.%N) before enable: $(default_network)" >>"$dir/switch.log"
      adb shell svc wifi enable
      echo "$(date -u +%T.%N) wifi enabled: $(default_network)" >>"$dir/switch.log"
    else
      echo "no ready-change within 180 s" >>"$dir/switch.log"
    fi
  fi
  wait_for "done-$kind.json" 900 || echo "no done-$kind.json within 900 s" >>"$dir/timeout.txt"
  adb shell dumpsys window | grep -E 'mCurrentFocus|mFocusedApp' >"$dir/focus.txt" || true
  adb exec-out screencap -p >"$dir/screen.png"
  for f in "$kind.json" first.rgba first.samples jump.rgba jump.samples scroll.rgba scroll.samples; do
    has "$f" && adb exec-out run-as "$PKG" cat "files/$f" >"$dir/$f"
  done
  timeout 30 adb logcat -d -s AndroidRuntime:E System.err:W >"$dir/logcat.txt" 2>&1 || true
  echo "round $round $kind: $(head -c 300 "$dir/$kind.json" 2>/dev/null || echo none)"
}

for round in $(seq "$ROUNDS"); do
  visit "$round" plain
  visit "$round" change
done
