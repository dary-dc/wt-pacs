#!/usr/bin/env bash
# No web view, the Rust session under Compose: the fill asked, Wi-Fi lost once a frame is on the wire and back 20 s on,
# in a change visit and its plain twin, each visit's files in OUT/<round>-<visit>/:
# docs/app/evidence/change-with-frame-on-wire.md.
#   compose_change.sh SERIES.sbnd METADATA.json APK ORDER    run from the trial's tree, the emulator booted, KBIT set
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$PWD"
SBND=$1 METADATA=$2 APK=$3 ORDER=$4
OUT="$(mkdir -p "${OUT:-out}" && cd "${OUT:-out}" && pwd)"
PKG=net.wtpacs.composeapp
ON_WIRE=65536

source "$ROOT/lab/compose-app/serve.sh"
trap 'kill "$SERVED" 2>/dev/null || true; "$HERE/shape.sh" off; adb shell svc wifi enable || true' EXIT
serve "$SBND" "$METADATA" "$OUT" 10.0.2.2
adb install -r "$APK" >/dev/null
adb shell settings put global hide_error_dialogs 1
"$HERE/shape.sh" on "$SERVER_PORT" "$KBIT"

has() { [[ "$(adb shell "run-as $PKG test -e files/$1 && echo yes" 2>/dev/null | tr -d '\r')" == yes ]]; }
wait_for() {
  for _ in $(seq "$2"); do has "$1" && return 0; sleep 1; done
  return 1
}
bytes() { "$HERE/shape.sh" bytes; }
default_network() { adb shell dumpsys connectivity | grep -m1 -oE 'Active default network: [0-9]+' || true; }
mark() { echo "{\"at_ms\": $(date +%s%3N), \"event\": \"$1\", \"bytes\": $(bytes), \"default\": \"$(default_network)\"}" >>"$dir/changes.jsonl"; }

round=0
for visit in $ORDER; do
  round=$((round + 1))
  dir="$OUT/$round-$visit" && mkdir -p "$dir"
  adb shell am force-stop "$PKG"
  adb shell pm clear "$PKG" >/dev/null
  adb shell svc wifi enable
  sleep 5
  adb shell "run-as $PKG mkdir -p files"
  adb shell "run-as $PKG sh -c 'cat > files/visit.json'" <"$OUT/visit.json"
  adb logcat -c || true
  mark open
  # Both visits are the app's change visit, so both ask frame 0 alone and then the rest on the runner's go.
  adb shell "am start -W -n $PKG/.MainActivity --es visit change" >/dev/null
  if wait_for ready-change.json 180; then
    mark go
    adb shell run-as "$PKG" touch files/go
    go=$(bytes)
    for _ in $(seq 400); do (($(bytes) - go >= ON_WIRE)) && break; sleep 0.05; done
    mark on-wire
    if [[ $visit == change ]]; then
      adb shell svc wifi disable
      mark wifi-disabled
      sleep 1 && adb exec-out screencap -p >"$dir/lost.png"
      sleep 19
      mark before-enable
      adb shell svc wifi enable
      mark wifi-enabled
      sleep 1 && adb exec-out screencap -p >"$dir/back.png"
    fi
  else
    echo "no ready-change within 180 s" >>"$dir/timeout.txt"
  fi
  wait_for done-change.json 900 || echo "no done-change.json within 900 s" >>"$dir/timeout.txt"
  mark done
  has change.json && adb exec-out run-as "$PKG" cat files/change.json >"$dir/visit.json"
  timeout 30 adb logcat -d -s AndroidRuntime:E System.err:W >"$dir/logcat.txt" 2>&1 || true
  echo "round $round $visit: $(head -c 300 "$dir/visit.json" 2>/dev/null || echo none)"
done
