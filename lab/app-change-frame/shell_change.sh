#!/usr/bin/env bash
# The page kept, its frames through the port: a slice asked, the network changed once its frame is on the wire, in a
# change visit and its plain twin, rows appended to OUT/rows.jsonl: docs/app/evidence/change-with-frame-on-wire.md.
#   shell_change.sh SERIES.sbnd METADATA.json WEBVIEW_LABEL ORDER    run from the trial's tree (lab/viewer-shell), the
#   emulator booted; ORDER is the visits' seeded order, e.g. "change plain plain change"; GRADLE= the gradle command
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$PWD"
SBND=$1 METADATA=$2 LABEL=$3 ORDER=$4
OUT="$(mkdir -p "${OUT:-out}" && cd "${OUT:-out}" && pwd)"
LINK=messages
PKG=net.wtpacs.viewershell
SHELL_DIR="$ROOT/lab/viewer-shell/android"
ON_WIRE=65536

source "$ROOT/lab/viewer-shell/serve.sh"
trap 'kill "${SERVED[@]}" 2>/dev/null || true; wait "${SERVED[@]}" 2>/dev/null || true; "$HERE/shape.sh" off; adb shell svc wifi enable || true' EXIT
LINK=port serve "$SBND" "$METADATA" "$OUT/host-$LABEL"
adb reverse "tcp:$RELAY_PORT" "tcp:$RELAY_PORT"
mkdir -p "$OUT/drive" && cp "$ROOT/lab/viewer-shell/drive.js" "$OUT/drive/"
(cd "$SHELL_DIR" && SITE="$SITE" DRIVE="$OUT/drive" $GRADLE assembleDebug)
adb install -r "$SHELL_DIR/app/build/outputs/apk/debug/app-debug.apk" >/dev/null
"$HERE/shape.sh" on "$RELAY_PORT" "$KBIT"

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
has() { [[ "$(adb shell "run-as $PKG test -e files/$1 && echo yes" 2>/dev/null | tr -d '\r')" == yes ]]; }
bytes() { "$HERE/shape.sh" bytes; }
now_ms() { date +%s%3N; }
default_is() {
  python3 -I -c "import json, sys; sys.path.insert(0, sys.argv[1]); import emulator_networks as e
s, w = e.wait_for('adb', sys.argv[2], 30); print(json.dumps({'default': e.default_transport(s), 'waited_s': w}))" \
    "$ROOT/lab/session-survival" "$1"
}

# One slice asked; in a change visit the network changed by $3 once $ON_WIRE bytes of its frame have left.
ask() {
  local k=$1 visit=$2 change=$3 shot=$4 asked at changed=null arrived=false done_at net=null got
  adb shell run-as "$PKG" rm -f "files/step-$k.json"
  asked=$(bytes)
  adb shell "am start -n $PKG/.MainActivity --es step $k" >/dev/null
  for _ in $(seq 400); do (($(bytes) - asked >= ON_WIRE)) && break; sleep 0.05; done
  at=$(bytes)
  if [[ $visit == change ]]; then
    has "step-$k.json" && arrived=true
    adb shell svc wifi "$change"
    changed=$(bytes)
  fi
  sleep 1
  adb exec-out screencap -p >"$shot"
  got=$(wait_for "step-$k" 60)
  done_at=$(bytes)
  [[ $visit == change ]] && net=$(default_is "$([[ $change == disable ]] && echo CELLULAR || echo WIFI)")
  printf '{"slice": %s, "bytes": {"asked": %s, "on_wire": %s, "changed": %s, "settled": %s}, "arrived_before_change": %s, "network": %s, "result": %s}' \
    "$k" "$asked" "$at" "$changed" "$done_at" "$arrived" "$net" "$got"
}

round=0
for visit in $ORDER; do
  round=$((round + 1))
  dir="$OUT/$LABEL-$round-$visit" && mkdir -p "$dir"
  adb shell svc wifi enable && default_is WIFI >/dev/null
  adb shell pm clear "$PKG" >/dev/null
  start_bytes=$(bytes)
  adb shell "am start -W -S -n $PKG/.MainActivity --es page '/client/viewer/index.html?fill=0' --es visit change --es link $LINK" >/dev/null
  first=$(wait_for change 240)
  lost=$(ask 20 "$visit" disable "$dir/slice20.png")
  back=$(ask 40 "$visit" enable "$dir/slice40.png")
  adb shell am force-stop "$PKG"
  printf '{"way": "port", "webview": "%s", "kbit": %s, "visit": "%s", "order": %s, "bytes": {"start": %s, "end": %s}, "first": %s, "lost": %s, "back": %s}\n' \
    "$LABEL" "$KBIT" "$visit" "$round" "$start_bytes" "$(bytes)" "$first" "$lost" "$back" >>"$OUT/rows.jsonl"
  echo "$LABEL $round $visit: $(tail -1 "$OUT/rows.jsonl" | head -c 400)"
done
