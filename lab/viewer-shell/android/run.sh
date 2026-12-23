#!/usr/bin/env bash
# Every visit of docs/native/evidence/viewer-in-app-shell.md on the booted emulator, rows appended to OUT/rows.jsonl.
#   lab/viewer-shell/android/run.sh SERIES.sbnd METADATA.json WEBVIEW_LABEL   adb on PATH; GRADLE= the gradle command;
#   series-server, loopback-relay and client/transport/ts/dist/ws-session.js built
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2 LABEL=$3
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-3}"
PKG=net.wtpacs.viewershell
# The page kept open after its check, so the cache's trailing writes land (client/transport/cache.js `write`).
LINGER=15
mkdir -p "$OUT"

source "$HERE/../serve.sh"
trap 'kill "${SERVED[@]}" 2>/dev/null || true; adb reverse --remove-all || true' EXIT
serve "$SBND" "$METADATA" "$OUT/host-$LABEL"
adb reverse "tcp:$RELAY_PORT" "tcp:$RELAY_PORT"

mkdir -p "$OUT/drive" && cp "$HERE/../drive.js" "$OUT/drive/"
(cd "$HERE" && SITE="$SITE" DRIVE="$OUT/drive" $GRADLE assembleDebug)
adb install -r "$HERE/app/build/outputs/apk/debug/app-debug.apk" >/dev/null

# Waits up to $2 seconds for the app's files/$1.json and prints it, or "timeout".
wait_for() {
  local got
  for _ in $(seq "$2"); do
    got=$(adb exec-out run-as "$PKG" cat "files/$1.json" 2>/dev/null || true)
    if [[ $got == '{'* ]]; then echo "$got"; return; fi
    sleep 1
  done
  got=$(adb exec-out run-as "$PKG" cat files/progress.json 2>/dev/null || true)
  [[ $got == '{'* ]] || got=null
  echo "{\"timeout\": $got}"
}

start() { adb shell "am start -W $1 -n $PKG/.MainActivity --es page '$2' --es visit $3" >/dev/null; }

# One visit: check (the page's own check) or return (drive.js's steps, the app sent home and brought back between them).
visit() {
  local round=$1 name=$2 kind=$3 page=$4 result
  start -S "$page" "$kind"
  if [[ $kind == check ]]; then
    result=$(wait_for check 420)
    sleep "$LINGER"
  else
    local before
    before=$(wait_for before 240)
    adb shell input keyevent KEYCODE_HOME
    sleep 15
    adb shell "am start -n $PKG/.MainActivity" >/dev/null
    result=$(printf '{"before": %s, "return": %s}' "$before" "$(wait_for return 60)")
  fi
  adb shell am force-stop "$PKG"
  printf '{"system": "android", "runtime": "%s", "round": %s, "visit": "%s", "result": %s}\n' "$LABEL" "$round" "$name" "$result" >>"$OUT/rows.jsonl"
  echo "$LABEL round $round $name: $(head -c 200 <<<"$result")"
}

CHECK="/client/viewer/index.html?check=1&deadline=300"
# DIAGNOSE=1: the first visit under DevTools, reloaded once attached, then stop; a setup run's, not a pass's.
if [[ ${DIAGNOSE:-0} == 1 ]]; then
  adb shell pm clear "$PKG" >/dev/null
  start -S "$CHECK" check
  sleep 3
  adb forward tcp:9333 "localabstract:webview_devtools_remote_$(adb shell pidof "$PKG" | tr -d '\r')"
  node "$HERE/devtools.mjs" 9333 60 "$OUT/devtools-$LABEL.jsonl" || true
  adb forward --remove tcp:9333 || true
  adb shell am force-stop "$PKG"
  exit 0
fi
for round in $(seq "$ROUNDS"); do
  adb shell pm clear "$PKG" >/dev/null
  visit "$round" first check "$CHECK"
  # A first visit that never reports will not report on a repeat: the arm stops, its row kept.
  tail -1 "$OUT/rows.jsonl" | grep -q '"result": {"timeout"' && break
  visit "$round" again check "$CHECK"
  adb shell pm clear "$PKG" >/dev/null
  visit "$round" return return "/client/viewer/index.html?fill=0"
done
