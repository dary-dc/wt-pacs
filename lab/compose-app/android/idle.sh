#!/usr/bin/env bash
# The idle visits of docs/native/evidence/idle-session-redial.md §Protocol on the booted emulator, one arm's app per
# visit in ORDER, each visit's files in OUT/<round>-<arm>/ and the server's log in OUT/host/.
#   idle.sh SERIES.sbnd METADATA.json APKS ORDER    APKS holds <arm>.apk for each arm ORDER names; series-server built
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2 APKS=$3 ORDER=$4
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
PKG=net.wtpacs.composeapp

source "$HERE/../serve.sh"
trap 'kill "$SERVED" 2>/dev/null || true' EXIT
serve "$SBND" "$METADATA" "$OUT" 10.0.2.2
adb shell settings put global hide_error_dialogs 1

has() { [[ "$(adb shell "run-as $PKG test -e files/$1 && echo yes" 2>/dev/null | tr -d '\r')" == yes ]]; }
wait_for() {
  for _ in $(seq "$2"); do has "$1" && return 0; sleep 1; done
  return 1
}

round=0
for arm in $ORDER; do
  round=$((round + 1))
  dir="$OUT/$round-$arm" && mkdir -p "$dir"
  adb uninstall "$PKG" >/dev/null 2>&1 || true
  adb install "$APKS/$arm.apk" >/dev/null
  adb shell "run-as $PKG mkdir -p files"
  adb shell "run-as $PKG sh -c 'cat > files/visit.json'" <"$OUT/visit.json"
  adb logcat -c || true
  echo "{\"at_ms\": $(date +%s%3N), \"event\": \"open\"}" >>"$dir/changes.jsonl"
  adb shell "am start -W -n $PKG/.MainActivity --es visit idle" >/dev/null
  wait_for done-idle.json 300 || echo "no done-idle.json within 300 s" >>"$dir/timeout.txt"
  has idle.json && adb exec-out run-as "$PKG" cat files/idle.json >"$dir/idle.json"
  timeout 30 adb logcat -d -s AndroidRuntime:E System.err:W >"$dir/logcat.txt" 2>&1 || true
  adb shell am force-stop "$PKG"
  python3 "$HERE/idle_rows.py" "$dir" "$arm" | tee -a "$OUT/idle.jsonl"
done
