#!/usr/bin/env bash
# Every visit of docs/app/evidence/chosen-quic-webtransport.md on the booted emulator, each visit's files in OUT/<round>-<arm>/:
# ROUNDS rounds of fill, asks and wrong-pin in SEED's order, then one change.
#   lab/chosen-quic-webtransport/run-android.sh SERIES.sbnd APK    adb on PATH; series-server built
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
SBND=$1 APK=$2
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-3}" SEED="${SEED:-20261226}"
PKG=net.wtpacs.chosenquic

source "$HERE/serve.sh"
trap 'kill "$SERVED" 2>/dev/null || true; rm -f "$OUT/host/key.pem"; adb shell svc wifi enable || true' EXIT
serve "$SBND" "$OUT" 10.0.2.2 "$SEED"
adb install -r "$APK" >/dev/null
adb shell settings put global hide_error_dialogs 1

has() { [[ "$(adb shell "run-as $PKG test -e files/$1 && echo yes" 2>/dev/null | tr -d '\r')" == yes ]]; }
wait_for() {
  for _ in $(seq "$2"); do has "$1" && return 0; sleep 1; done
  return 1
}
default_network() { adb shell dumpsys connectivity | grep -m1 -oE 'Active default network: [0-9]+' || true; }

visit() {
  local name=$1 arm=${1#*-} dir="$OUT/$1"
  mkdir -p "$dir"
  adb shell am force-stop "$PKG"
  adb shell pm clear "$PKG" >/dev/null
  adb shell "run-as $PKG mkdir -p files"
  adb shell "run-as $PKG sh -c 'cat > files/visit.json'" <"$OUT/visit.json"
  adb logcat -c || true
  echo "$name" >>"$OUT/order.txt"
  adb shell "am start -W -n $PKG/.MainActivity --es visit $arm" >/dev/null
  if [[ $arm == change ]]; then
    if wait_for ready-change.json 300; then
      echo "before: $(default_network)" >>"$dir/switch.log"
      adb shell svc wifi disable
      sleep 3
      echo "wifi disabled: $(default_network)" >>"$dir/switch.log"
      adb shell run-as "$PKG" touch files/go
      sleep 20
      adb shell svc wifi enable
      echo "wifi enabled: $(default_network)" >>"$dir/switch.log"
    else
      echo "no ready-change within 300 s" >>"$dir/switch.log"
    fi
  fi
  wait_for "done-$arm.json" 600 || echo "no done-$arm.json within 600 s" >"$dir/timeout.txt"
  has "$arm.json" && adb exec-out run-as "$PKG" cat "files/$arm.json" >"$dir/$arm.json"
  timeout 30 adb logcat -d -s AndroidRuntime:E System.err:W >"$dir/logcat.txt" 2>&1 || true
  echo "$name: $(head -c 300 "$dir/$arm.json" 2>/dev/null || echo none)"
}

for name in $(visits "$SEED" "$ROUNDS" fill asks wrong-pin); do visit "$name"; done
visit "$((ROUNDS + 1))-change"
