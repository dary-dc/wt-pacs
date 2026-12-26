#!/usr/bin/env bash
# Every visit of docs/native/evidence/viewer-in-app-shell.md on the booted emulator, rows appended to OUT/rows.jsonl.
#   lab/viewer-shell/android/run.sh SERIES.sbnd METADATA.json WEBVIEW_LABEL   adb on PATH; GRADLE= the gradle command;
#   series-server, loopback-relay and client/transport/ts/dist/{ws,app}-session.js built; LINK= ws (default), messages or
#   shared: the page's link to the frames, docs/native/evidence/viewer-without-socket.md, which adds the change visit;
#   or fallback, the `ts` client to the server (serve.sh)
#   VISITS=return runs the return visit alone, the app away AWAY seconds (15) by AWAY_BY: home (default) or screen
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
LINK=$([[ $LINK == ws || $LINK == fallback ]] && echo "$LINK" || echo port) serve "$SBND" "$METADATA" "$OUT/host-$LABEL-$LINK"
for _ in 1 2 3 4 5 6 7 8 9 10; do adb reverse "tcp:$RELAY_PORT" "tcp:$RELAY_PORT" && break; sleep 3; done

mkdir -p "$OUT/drive" && cp "$HERE/../drive.js" "$HERE/../progress.js" "$OUT/drive/"
# APK: the shell built already, on a phone CI's (docs/native/evidence/viewer-in-app-shell.md §On a phone).
if [[ -z ${APK:-} ]]; then
  (cd "$HERE" && SITE="$SITE" DRIVE="$OUT/drive" $GRADLE assembleDebug)
  APK="$HERE/app/build/outputs/apk/debug/app-debug.apk"
fi
adb install -r "$APK" >/dev/null

# Waits up to $2 seconds for the app's files/$1.json and prints it, or its last progress and the sockets as a timeout.
wait_for() {
  local got
  for _ in $(seq "$2"); do
    got=$(adb exec-out run-as "$PKG" cat "files/$1.json" 2>/dev/null || true)
    if [[ $got == '{'* ]]; then echo "$got"; return; fi
    sleep 1
  done
  got=$(adb exec-out run-as "$PKG" cat files/progress.json 2>/dev/null || true)
  [[ $got == '{'* ]] || got=null
  echo "{\"timeout\": $got, \"sockets\": $(sockets)}"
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
  local round=$1 first off on20 back on40
  adb shell svc wifi enable && default_is WIFI >/dev/null
  start -S "/client/viewer/index.html?preset=on-demand" change
  first=$(wait_for change 240)
  adb shell svc wifi disable
  off=$(default_is CELLULAR)
  on20=$(ask 20)
  adb shell svc wifi enable
  back=$(default_is WIFI)
  on40=$(ask 40)
  adb shell am force-stop "$PKG"
  printf '{"system": "android", "runtime": "%s", "link": "%s", "round": %s, "visit": "change", "result": {"first": %s, "off": %s, "slice20": %s, "on": %s, "slice40": %s}}\n' \
    "$LABEL" "$LINK" "$round" "$first" "$off" "$on20" "$back" "$on40" >>"$OUT/rows.jsonl"
  echo "$LABEL $LINK round $round change: $(head -c 300 <<<"$on40")"
}

# The time, the app's process state and the device's TCP lines on the relay's port, appended to $1.
held() {
  { date -u +%FT%TZ; adb shell dumpsys activity processes "$PKG" | head -60 || true
    adb shell cat /proc/net/tcp /proc/net/tcp6 2>/dev/null | grep -i ":$(printf %04X "$RELAY_PORT") " || true; } >>"$1"
}

# The app sent away for $1 s by $2 (home: another app in front; screen: the screen off), held 12 s in (past the
# freezer's 10 s) and at the end into $3: docs/app/evidence/page-kept-whole.md §8.
away() {
  if [[ $2 == screen ]]; then adb shell input keyevent KEYCODE_SLEEP; else adb shell input keyevent KEYCODE_HOME; fi
  if (($1 > 12)); then
    sleep 12
    held "$3"
    sleep $(($1 - 12))
    held "$3"
  else
    sleep "$1"
    held "$3"
  fi
  [[ $2 == screen ]] && adb shell input keyevent KEYCODE_WAKEUP && adb shell wm dismiss-keyguard
  return 0
}

# One visit: check (the page's own check) or return (drive.js's steps, the app sent home and brought back between them).
visit() {
  local round=$1 name=$2 kind=$3 page=$4 result t0
  # The last visit's files go before the launch: the app's own removal can come after wait_for's first read.
  adb shell run-as "$PKG" rm -f files/check.json files/before.json files/return.json
  t0=$(date +%s)
  start -S "$page" "$kind"
  if [[ $kind == check ]]; then
    result=$(wait_for check 420)
    sleep "$LINGER"
  else
    local before
    before=$(wait_for before 240)
    away "${AWAY:-15}" "${AWAY_BY:-home}" "$OUT/away-$LABEL-$round-$name.txt"
    adb shell "am start -n $PKG/.MainActivity" >/dev/null
    result=$(printf '{"before": %s, "away_s": %s, "away_by": "%s", "return": %s}' "$before" "${AWAY:-15}" "${AWAY_BY:-home}" "$(wait_for return 60)")
  fi
  adb shell am force-stop "$PKG"
  printf '{"system": "android", "runtime": "%s", "link": "%s", "round": %s, "visit": "%s", "start": %s, "end": %s, "result": %s}\n' \
    "$LABEL" "$LINK" "$round" "$name" "$t0" "$(date +%s)" "$result" >>"$OUT/rows.jsonl"
  echo "$LABEL $LINK round $round $name: $(head -c 200 <<<"$result")"
}

CHECK="/client/viewer/index.html?check=1&deadline=300"
# ROUND=<n> runs round n alone, so a job can interleave the shells round by round (android/interleave.sh).
for round in ${ROUND:-$(seq "$ROUNDS")}; do
  adb shell pm clear "$PKG" >/dev/null
  [[ ${VISITS:-all} == return ]] && { visit "$round" "return-${AWAY_BY:-home}-${AWAY:-15}" return "/client/viewer/index.html?preset=on-demand"; continue; }
  visit "$round" first check "$CHECK"
  # VISITS=first (udp_dropped.sh) stops each round there; a first visit that never reports stops the arm.
  [[ ${VISITS:-all} == first ]] && continue
  tail -1 "$OUT/rows.jsonl" | grep -q '"result": {"timeout"' && break
  visit "$round" again check "$CHECK"
  adb shell pm clear "$PKG" >/dev/null
  visit "$round" return return "/client/viewer/index.html?preset=on-demand"
  [[ $LINK == ws || $LINK == fallback ]] || change "$round"
done
