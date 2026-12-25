#!/usr/bin/env bash
# The phone cell's driver: Chrome on the one adb device, mobile data's linger and the one QUIC flag set and read back,
# handover.py's rounds in the written order, then Wi-Fi and the setting put back, the flags file and debug app removed.
# With APP, the app's web view in Chrome's place, the GET path's origin handed to it as a QUIC hint and no flag.
# docs/transport/evidence/frames-over-http3.md §The phone cell, §The phone cell in the app's web view
#
#   [BROWSER=com.android.chrome | APP=<package/activity>] [ORDER=<arms a round, rounds split by ;>] [PACE=1000] \
#     [PACE_MS=500] [SPKI=<base64>] \
#     [CLOCK_CMD=<prints the server's clock in ms>] \
#     lab/session-survival/fetch_fill_phone.sh <out-dir> <transport.json> <the GET path's origin>
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
TRANSPORT="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"
GET="${3:?the origin of the GET path, https://name:port}"
BROWSER="${BROWSER:-com.android.chrome}"
PACE="${PACE:-1000}"
A=built B='built&change=redial' C='built&change=recycle' D=fetch-fill
WILLIAMS="$A,$B,$D,$C;$B,$C,$A,$D;$C,$D,$B,$A;$D,$A,$C,$B"
ORDER="${ORDER:-$WILLIAMS;$WILLIAMS}"
FLAGS="_ --disable-fre --no-default-browser-check --no-first-run --origin-to-force-quic-on=${GET#https://}"
FLAGS="$FLAGS${SPKI:+ --ignore-certificate-errors-spki-list=$SPKI}"
HERE=lab/session-survival
PIDS=()
log() { echo "$(date -u +%H:%M:%S) $*" | tee -a "$OUT/driver.log"; }
setting() { adb shell settings get global mobile_data_always_on | tr -d '\r'; }
clocks() { echo "$1: phone $(adb shell date +%s%3N | tr -d '\r') laptop $(date +%s%3N)${CLOCK_CMD:+ server $($CLOCK_CMD)}" \
  | tee -a "$OUT/clocks.txt"; }

[[ "$(adb devices | grep -c 'device$')" == 1 ]] || { log "not one adb device"; exit 1; }
FOUND="$(setting)"
{ echo "flags file: $(adb shell cat /data/local/tmp/chrome-command-line 2>&1 | tr -d '\r')"
  echo "debug app: $(adb shell settings get global debug_app | tr -d '\r')"
  echo "web view flags file: $(adb shell cat /data/local/tmp/webview-command-line 2>&1 | tr -d '\r')"; } | tee "$OUT/found.txt"
restore() {
  for p in "${PIDS[@]:-}"; do kill "$p" 2>/dev/null || true; done
  adb shell cmd wifi set-wifi-enabled enabled || true
  if [[ -z "${APP:-}" ]]; then
    adb shell rm -f /data/local/tmp/chrome-command-line || true
    adb shell am clear-debug-app || true
  fi
  adb shell settings put global mobile_data_always_on "$FOUND" || true
  log "put back: Wi-Fi on, no flags file, no debug app, mobile_data_always_on $(setting)"
}
trap restore EXIT

adb shell getprop ro.build.fingerprint | tee "$OUT/phone.txt"
adb shell cmd wifi set-wifi-enabled enabled
adb shell settings put global mobile_data_always_on 0
echo "mobile_data_always_on: found $FOUND, set $(setting)" | tee "$OUT/always-on.txt"
[[ "$(setting)" == 0 ]] || { log "mobile_data_always_on did not read back 0"; exit 1; }
python3 $HERE/emulator_networks.py --adb "$(command -v adb)" watch > "$OUT/watch.jsonl" &
PIDS+=("$!")

if [[ -n "${APP:-}" ]]; then
  PACKAGE="${APP%%/*}"
  adb shell am force-stop "$PACKAGE"
  adb logcat -c
  adb shell am start -W -n "$APP" -a android.intent.action.VIEW -d about:blank --es quicOrigin "$GET" > /dev/null
  for _ in $(seq 30); do adb shell pidof "$PACKAGE" > /dev/null && break; sleep 1; done
  adb forward tcp:9222 "localabstract:webview_devtools_remote_$(adb shell pidof "$PACKAGE" | tr -d '\r')"
  for _ in $(seq 60); do curl -sf http://127.0.0.1:9222/json/version > "$OUT/devtools-version.json" && break; sleep 1; done
  SHELL_FACTS="$(adb logcat -d -s appshellprobe-cell:I | grep -o '{.*}' | tail -1)"
  { echo "driven: $APP"; adb shell dumpsys package "$PACKAGE" | grep -E 'versionName' | sort -u
    adb shell dumpsys webviewupdate | grep -i 'current webview package' | tr -d '\r'
    echo "the app: $SHELL_FACTS"; echo "flags: none of Chrome's"; } | tee "$OUT/browser.txt"
  [[ "$SHELL_FACTS" == *'"quicHint":"added"'* ]] || { log "the web view took no QUIC hint for $GET: no rounds"; exit 1; }
else
  adb shell "echo '$FLAGS' > /data/local/tmp/chrome-command-line"
  adb shell am set-debug-app --persistent "$BROWSER"
  adb shell am force-stop "$BROWSER"
  adb shell pm grant "$BROWSER" android.permission.POST_NOTIFICATIONS 2>/dev/null || true
  adb shell am start -W -n "$BROWSER/com.google.android.apps.chrome.Main" -d about:blank > /dev/null
  adb forward tcp:9222 localabstract:chrome_devtools_remote
  for _ in $(seq 60); do curl -sf http://127.0.0.1:9222/json/version > "$OUT/devtools-version.json" && break; sleep 1; done
  { echo "driven: $BROWSER"; adb shell dumpsys package "$BROWSER" | grep -E 'versionName' | sort -u
    echo "flags: $(adb shell cat /data/local/tmp/chrome-command-line | tr -d '\r')"; } | tee "$OUT/browser.txt"
fi

python3 server/dev-server.py --port 8792 --transport "$TRANSPORT" > /dev/null 2>&1 &
PIDS+=("$!")
adb reverse tcp:8792 tcp:8792
sleep 2
clocks "before the rounds"
run() { python3 $HERE/handover.py --adb "$(command -v adb)" run --base http://localhost:8792 --series cell \
  --fetch-origin "$GET" --pace "$PACE" --fill-ms $((60 * 2 * ${PACE_MS:-500})) ${APP:+--app "$APP"} "$@" 2>&1 \
  | tee -a "$OUT/driver.log"; }
log "reached on mobile data: both wires, Wi-Fi off from the page's start"
run --out "$OUT/reach.jsonl" --order 'built,fetch-fill' --fill 10 --to-mobile-at 0 --to-wifi-at 30 --settle 10
python3 -c 'import json, sys
rows = [json.loads(l) for l in open(sys.argv[1])]
sys.exit(not (len(rows) == 2 and all(r["result"] and len(r["result"]["frames"]) == 10 for r in rows)))' \
  "$OUT/reach.jsonl" || { log "a wire not reached on mobile data: no rounds"; exit 1; }
cellular() { python3 $HERE/emulator_networks.py --adb "$(command -v adb)" networks | grep -q CELLULAR; }
for _ in $(seq 45); do cellular || break; sleep 2; done
! cellular || { log "cellular up 90 s after the reach check, a request for it from: $(python3 $HERE/emulator_networks.py \
  --adb "$(command -v adb)" holders | tr '\n' ' ')- close that app and start again: no rounds"; exit 1; }
log "rounds: $ORDER"
STOPPED=0
run --out "$OUT/handover.jsonl" --order "$ORDER" --fill 60 --cellular-down-s 90 --held-stop 3 || STOPPED=1
clocks "after the rounds"
echo "clocks: emulator $(adb shell date +%s%3N | tr -d '\r') host $(date +%s%3N)" > "$OUT/net-clocks.txt"
python3 $HERE/emulator_networks.py rounds "$OUT/handover.jsonl" "$OUT/watch.jsonl" "$OUT/net-clocks.txt" > "$OUT/drops.jsonl"
[[ "$STOPPED" == 0 ]] || { log "stopped: cellular up before 3 tries in a row; the rows so far are kept"; exit 1; }
