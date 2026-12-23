#!/usr/bin/env bash
# Every visit of docs/native/evidence/viewer-in-app-shell.md on the booted emulator, rows appended to OUT/rows.jsonl.
#   lab/viewer-shell/android/run.sh SERIES.sbnd METADATA.json WEBVIEW_LABEL   adb on PATH; GRADLE= the gradle command;
#   series-server, loopback-relay and client/transport/ts/dist/{ws,app}-session.js built; LINK= ws (default), messages or
#   shared: the page's link to the frames, docs/native/evidence/viewer-without-socket.md, which adds the change visit;
#   own: the page dialling the server itself, both arms of docs/native/evidence/viewer-over-its-own-webtransport.md
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2 LABEL=$3
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-3}"
LINK="${LINK:-ws}"
PKG=net.wtpacs.viewershell
# The page kept open after its check, so the cache's trailing writes land (client/transport/cache.js `write`).
LINGER=15
mkdir -p "$OUT"

source "$HERE/../serve.sh"
# Waited on, so the next arm's server finds its ports free.
trap 'kill "${SERVED[@]}" 2>/dev/null || true; wait "${SERVED[@]}" 2>/dev/null || true; adb reverse --remove-all || true' EXIT
if [[ $LINK == own ]]; then
  serve_own "$SBND" "$METADATA" "$OUT/host-$LABEL-own" 10.0.2.2 http://127.0.0.1:47200
  export LAB_RES="$OUT/host-$LABEL-own/res"
  mkdir -p "$LAB_RES/raw" "$LAB_RES/xml" && cp "$ROOT_PEM" "$LAB_RES/raw/lab_root.pem"
  sed 's|<certificates src="system" />|&<certificates src="@raw/lab_root" />|' "$HERE/app/lab-res/xml/network_security_config.xml" \
    >"$LAB_RES/xml/network_security_config.xml"
else
  LINK=$([[ $LINK == ws ]] && echo ws || echo port) serve "$SBND" "$METADATA" "$OUT/host-$LABEL-$LINK"
  adb reverse "tcp:$RELAY_PORT" "tcp:$RELAY_PORT"
fi
ARM=$LINK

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

start() { adb shell "am start -W $1 -n $PKG/.MainActivity --es page '$2' --es visit $3 --es link $LINK" >/dev/null; }

# The default network's transport once it is $1, or after 30 s: lab/session-survival/emulator_networks.py.
default_is() {
  python3 -I -c "import json, sys; sys.path.insert(0, sys.argv[1]); import emulator_networks as e
s, w = e.wait_for('adb', sys.argv[2], 30); print(json.dumps({'default': e.default_transport(s), 'waited_s': w}))" \
    "$ROOT/lab/session-survival" "$1"
}

# A slice asked of the open page (the app started again with `step`), its result once painted or timed out.
ask() {
  adb shell "am start -n $PKG/.MainActivity --es step $1" >/dev/null
  wait_for "step-$1" 40
}

# The change visit: the first frame, Wi-Fi off and a slice asked, Wi-Fi on and another.
change() {
  local round=$1 first off on20 back on40 t0=$(date +%s)
  adb shell svc wifi enable && default_is WIFI >/dev/null
  start -S "/client/viewer/index.html?fill=0$QUERY" change
  first=$(wait_for change 240)
  adb shell svc wifi disable
  off=$(default_is CELLULAR)
  on20=$(ask 20)
  adb shell svc wifi enable
  back=$(default_is WIFI)
  on40=$(ask 40)
  adb shell am force-stop "$PKG"
  printf '{"system": "android", "runtime": "%s", "link": "%s", "round": %s, "visit": "change", "start": %s, "end": %s, "result": {"first": %s, "off": %s, "slice20": %s, "on": %s, "slice40": %s}}\n' \
    "$LABEL" "$ARM" "$round" "$t0" "$(date +%s)" "$first" "$off" "$on20" "$back" "$on40" >>"$OUT/rows.jsonl"
  echo "$LABEL $ARM round $round change: $(head -c 300 <<<"$on40")"
}

# One visit: check (the page's own check) or return (drive.js's steps, the app sent home and brought back between them).
visit() {
  local round=$1 name=$2 kind=$3 page=$4$QUERY result t0=$(date +%s)
  # The last visit's files go before the launch: the app's own removal can come after wait_for's first read.
  adb shell run-as "$PKG" rm -f files/check.json files/before.json files/return.json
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
  printf '{"system": "android", "runtime": "%s", "link": "%s", "round": %s, "visit": "%s", "start": %s, "end": %s, "result": %s}\n' \
    "$LABEL" "$ARM" "$round" "$name" "$t0" "$(date +%s)" "$result" >>"$OUT/rows.jsonl"
  echo "$LABEL $ARM round $round $name: $(head -c 200 <<<"$result")"
}

CHECK="/client/viewer/index.html?check=1&deadline=300"
QUERY=
# One arm's visits from a cleared app; 1 when its first visit never reported.
visits() {
  local round=$1
  adb shell pm clear "$PKG" >/dev/null
  visit "$round" first check "$CHECK"
  # A first visit that never reports will not report on a repeat: the arm stops, its row kept.
  tail -1 "$OUT/rows.jsonl" | grep -q '"result": {"timeout"' && return 1
  visit "$round" again check "$CHECK"
  adb shell pm clear "$PKG" >/dev/null
  visit "$round" return return "/client/viewer/index.html?fill=0"
  [[ $LINK == ws ]] || change "$round"
}
for round in $(seq "$ROUNDS"); do
  if [[ $LINK != own ]]; then visits "$round" || break; continue; fi
  for arm in $(own_arms "$round"); do
    ARM="own-$arm" QUERY=$(own_query "$arm" 10.0.2.2)
    visits "$round" || true
  done
done
