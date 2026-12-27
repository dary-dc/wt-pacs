#!/usr/bin/env bash
# The page's process ended, each cause in turn, on the booted emulator: docs/app/evidence/route-a-process-gone.md.
#   lab/viewer-shell/android/gone.sh SERIES.sbnd METADATA.json LABEL   as run.sh: adb on PATH, GRADLE=, the host's side
#   built; LINK= ws (default) or shared (the `app` client, the shell's Rust session); RECOVER=none the handler removed
# A row a cause to OUT/gone.jsonl; screenshots to OUT/shots/.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2 LABEL=$3
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-3}"
LINK="${LINK:-ws}"
RECOVER="${RECOVER:-on}"
PKG=net.wtpacs.viewershell
PAGE="/client/viewer/index.html"
mkdir -p "$OUT/shots"

# Root, to end a process as the system's low-memory killer does (SIGKILL); before `adb reverse`, which adbd's restart drops.
adb root >/dev/null && sleep 3 && adb wait-for-device
source "$HERE/../serve.sh"
trap 'kill "${SERVED[@]}" 2>/dev/null || true; wait "${SERVED[@]}" 2>/dev/null || true; adb reverse --remove-all || true' EXIT
LINK=$([[ $LINK == ws ]] && echo ws || echo port) serve "$SBND" "$METADATA" "$OUT/host-$LABEL-$LINK-$RECOVER"
for _ in 1 2 3 4 5 6 7 8 9 10; do adb reverse "tcp:$RELAY_PORT" "tcp:$RELAY_PORT" && break; sleep 3; done
mkdir -p "$OUT/drive" && cp "$HERE/../drive.js" "$HERE/../progress.js" "$OUT/drive/"
(cd "$HERE" && SITE="$SITE" DRIVE="$OUT/drive" $GRADLE assembleDebug)
adb install -r "$HERE/app/build/outputs/apk/debug/app-debug.apk" >/dev/null

file() { adb exec-out run-as "$PKG" cat "files/$1.json" 2>/dev/null || true; }

# Waits up to $2 seconds for files/$1.json and prints it, else "timeout".
wait_for() {
  local got
  for _ in $(seq "$2"); do
    got=$(file "$1")
    if [[ $got == '{'* ]]; then echo "$got"; return; fi
    sleep 1
  done
  echo '"timeout"'
}

ms() { date +%s%3N; }
app_pid() { adb shell pidof "$PKG" | tr -d '\r' || true; }
renderers() { adb shell ps -A -o PID,NAME | awk '/sandboxed_process/ {print $1}' | tr '\n' ' ' | sed 's/ $//'; }
shot() { adb exec-out screencap -p >"$OUT/shots/$LABEL-$LINK-$RECOVER-$1.png" || true; }
json() { python3 -I -c 'import json, sys; print(json.dumps(sys.argv[1]))' "$1"; }
start() { adb shell "am start -W ${1:-} -n $PKG/.MainActivity --es page '$PAGE' --es visit gone --es link $LINK --es recover $RECOVER ${2:+--es crash $2}" >/dev/null; }

# One row: what was forced ($2, $3), the processes before and after, and what the shell wrote after.
row() {
  local round=$1 cause=$2 how=$3 t0=$4 renderers0=$5 app0=$6 result=$7
  printf '{"system": "android", "runtime": "%s", "host": "host-%s-%s-%s", "link": "%s", "recover": "%s", "round": %s, "cause": "%s", "how": %s, "at": %s, "end": %s, "renderers": {"before": %s, "after": %s}, "app": {"before": %s, "after": %s}, "slice": %s, "result": %s}\n' \
    "$LABEL" "$LABEL" "$LINK" "$RECOVER" "$LINK" "$RECOVER" "$round" "$cause" "$(json "$how")" "$t0" "$(ms)" "$(json "$renderers0")" "$(json "$(renderers)")" \
    "$(json "$app0")" "$(json "$(app_pid)")" "$(file slice | grep '^{' || echo null)" "$result" >>"$OUT/gone.jsonl"
  echo "$LABEL $LINK $RECOVER round $round $cause: $(head -c 240 <<<"$result")"
}

# Forces $2 by $3 (a command), then waits for the recovered page.
forced() {
  local round=$1 cause=$2 how=$3 r0 a0 t0
  adb shell run-as "$PKG" rm -f files/recovered.json
  r0=$(renderers) a0=$(app_pid) t0=$(ms)
  eval "$how" || echo "forcing $cause failed: $how"
  if [[ $RECOVER == none ]]; then
    sleep 15
    shot "$round-$cause"
    row "$round" "$cause" "$how" "$t0" "$r0" "$a0" "$(printf '{"progress": %s}' "$(file progress | grep '^{' || echo null)")"
    return
  fi
  row "$round" "$cause" "$how" "$t0" "$r0" "$a0" "$(wait_for recovered 150)"
  shot "$round-$cause"
}

for round in $(seq "$ROUNDS"); do
  adb shell pm clear "$PKG" >/dev/null
  # In the fill: the first page crashed by the shell at its first picture (MainActivity's `crash=first`).
  forced "$round" fill "start -S first"
  [[ $RECOVER == none ]] && { adb shell am force-stop "$PKG"; continue; }
  # The fill's page died at slice 1: a third of the way in, so the later causes keep a slice that is not the first.
  k=$(file slice | python3 -I -c 'import json, sys; print(int(json.load(sys.stdin)["shown"].split(" / ")[1]) // 3)' || echo 2)
  adb shell "am start -n $PKG/.MainActivity --es step $k" >/dev/null
  echo "round $round slice $k: $(wait_for "step-$k" 40 | head -c 160)"
  # At rest: the fill over and the cache's writes landed (run.sh's LINGER).
  sleep 20
  forced "$round" rest 'adb shell kill -9 $(renderers)'
  r0=$(renderers) a0=$(app_pid) t0=$(ms) k=$(file slice | python3 -I -c 'import json, sys; print(json.load(sys.stdin)["kept"])' || echo 1)
  adb shell am send-trim-memory "$PKG" RUNNING_CRITICAL
  sleep 10
  adb shell "am start -n $PKG/.MainActivity --es step $k" >/dev/null
  row "$round" memory "am send-trim-memory RUNNING_CRITICAL, then slice $k asked" "$t0" "$r0" "$a0" "$(wait_for "step-$k" 40)"
  # The app's own process, as the low-memory killer ends one in the background, then opened again.
  adb shell input keyevent KEYCODE_HOME
  sleep 3
  forced "$round" app "adb shell kill -9 \$(app_pid); sleep 3; start"
  adb shell am force-stop "$PKG"
done
