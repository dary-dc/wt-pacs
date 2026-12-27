#!/usr/bin/env bash
# The visits of docs/native/evidence/under-page-whole.md on the booted emulator: rows to OUT/rows.jsonl, the screen and
# the painter's read-back at each mark to OUT/shots/, the verdict to OUT/verdict.json.
#   lab/viewer-shell/android/whole.sh VIEW.sbnd VIEW.metadata.json EXACT.sbnd EXACT.metadata.json REV LABEL
# adb on PATH; GRADLE= the gradle command; NDK= the Android NDK; BUILD= decode.sh's build; series-server built
# VISITS= a list of server-restart visits, run alone in a seeded order each round; UNKEYED= the unkeyed.patch server build
# HIDDEN= seconds away for the hidden visits (home, screen-off, their -owed forms and the mutant screen-off-unchecked-owed),
# run alone in a seeded order each round
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
VIEW=$1 VIEW_META=$2 EXACT=$3 EXACT_META=$4 REV=$5 LABEL=$6
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-3}"
PKG=net.wtpacs.viewershell
# The emulator's alias for this host's loopback, where both servers listen.
WT_HOST=10.0.2.2
VIEW_PORT=4433 EXACT_PORT=4434
mkdir -p "$OUT/shots" "$OUT/build/jni/x86_64" "$OUT/logs" "$OUT/host"
: >"$OUT/rows.jsonl"

openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$OUT/host/key.pem" -out "$OUT/host/cert.pem" -days 2 -nodes \
  -subj '/CN=localhost' -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1,IP:10.0.2.2' 2>/dev/null
HASH="$(openssl x509 -in "$OUT/host/cert.pem" -outform DER | openssl dgst -sha256 | awk '{print $NF}')"
declare -A SERVED SERVED_BY
trap 'kill "${SERVED[@]}" 2>/dev/null || true' EXIT
# serve_series NAME PORT --series SBND | --root DIR [BIN]
serve_series() {
  local name=$1 port=$2 bin=${5:-$ROOT/target/release/series-server}
  [[ ! -f $OUT/host/$name.out ]] || cat "$OUT/host/$name.out" >>"$OUT/host/$name.ended.out"
  SERVED_BY[$name]=$bin
  echo "# process ${STEM:-start} $(date +%s%3N)" >"$OUT/host/$name.out"
  NO_COLOR=1 RUST_LOG=quinn_proto::endpoint=debug "$bin" --port "$port" "$3" "$4" --raw-quic --cert-pem "$OUT/host/cert.pem" \
    --key-pem "$OUT/host/key.pem" >>"$OUT/host/$name.out" 2>>"$OUT/host/$name.log" &
  SERVED[$name]=$!
  until grep -q '^cert_sha256=' "$OUT/host/$name.out"; do kill -0 "${SERVED[$name]}" || { cat "$OUT/host/$name.log"; exit 1; }; sleep 0.2; done
}
serve_series view "$VIEW_PORT" --series "$VIEW"
serve_series exact "$EXACT_PORT" --series "$EXACT"
EXACT_ID="$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["exactSeries"])' "$VIEW_META")"
SITE="$OUT/site"
"$HERE/../whole/site.sh" "$REV" "$SITE" "$VIEW_META" "$EXACT_ID" "$EXACT_META" "https://$WT_HOST:$VIEW_PORT/" "$HASH"

BIN="${NDK:?}/toolchains/llvm/prebuilt/linux-x86_64/bin"
rustup target add x86_64-linux-android >/dev/null
install_app() {
  (cd "$ROOT/lab" && INGEST_BUILD="${BUILD:?}" CARGO_TARGET_X86_64_LINUX_ANDROID_LINKER="$BIN/x86_64-linux-android26-clang" \
    CC_x86_64_linux_android="$BIN/x86_64-linux-android26-clang" AR_x86_64_linux_android="$BIN/llvm-ar" \
    cargo rustc -q --release --target x86_64-linux-android -p app-painter --crate-type cdylib 2>>"$OUT/build/rustc.txt") \
    || { cat "$OUT/build/rustc.txt"; exit 1; }
  cp "$ROOT/target/x86_64-linux-android/release/libapp_painter.so" "$OUT/build/jni/x86_64/"
  (cd "$HERE" && SITE="$SITE" JNI="$OUT/build/jni" $GRADLE assembleDebug)
  adb install -r "$HERE/app/build/outputs/apk/debug/app-debug.apk" >/dev/null
}
# The mutant dial-awaited built once beside the fix, so the two interleave each round.
git -C "$ROOT" apply "$HERE/../whole/dial-awaited.patch"
install_app
cp "$HERE/app/build/outputs/apk/debug/app-debug.apk" "$OUT/build/dial-awaited.apk"
git -C "$ROOT" apply -R "$HERE/../whole/dial-awaited.patch"
if [[ -n ${HIDDEN:-} ]]; then
  git -C "$ROOT" apply "$HERE/../whole/shown-unchecked.patch"
  install_app
  cp "$HERE/app/build/outputs/apk/debug/app-debug.apk" "$OUT/build/shown-unchecked.apk"
  git -C "$ROOT" apply -R "$HERE/../whole/shown-unchecked.patch"
fi
install_app
cp "$HERE/app/build/outputs/apk/debug/app-debug.apk" "$OUT/build/fix.apk"
adb shell settings put secure immersive_mode_confirmations confirmed
adb shell settings put global hide_error_dialogs 1

file() { adb exec-out run-as "$PKG" cat "files/$1" 2>/dev/null || true; }
# Waits up to $2 seconds for the app's files/$1.json and prints it, or "timeout" (or "ended" once the app is gone).
wait_for() {
  local got end=$(( $(date +%s) + $2 ))
  while (( $(date +%s) < end )); do
    got=$(file "$1.json")
    if [[ $got == '{'* ]]; then echo "$got"; return; fi
    [[ -n "$(adb shell pidof "$PKG" | tr -d '\r')" ]] || { echo '"ended"'; return; }
    sleep "${3:-2}"
  done
  echo '"timeout"'
}
shoot() {
  adb shell dumpsys window | grep -m1 mCurrentFocus | tr -d '\r' >"$OUT/shots/$1-$2.focus.txt" || true
  adb exec-out screencap >"$OUT/shots/$1-$2.raw" || true
  file "$2.rgba" >"$OUT/shots/$1-$2.rgba"
  [[ -s "$OUT/shots/$1-$2.rgba" ]] || rm -f "$OUT/shots/$1-$2.rgba"
}
# A dialog already up (the emulator's "System UI isn't responding", shown before error dialogs were hidden) answered "Wait",
# as paint-under-page.md's amended protocol does.
clear_dialogs() {
  local x y
  for _ in 1 2 3 4 5; do
    adb shell dumpsys window | grep -m1 mCurrentFocus | grep -q 'Not Responding' || return 0
    adb shell uiautomator dump /data/local/tmp/ui.xml >/dev/null 2>&1 || true
    read -r x y < <(adb exec-out cat /data/local/tmp/ui.xml | grep -o 'text="Wait"[^>]*bounds="\[[0-9]*,[0-9]*' | sed 's/.*\[//; s/,/ /') || true
    [[ -n ${x:-} ]] && adb shell input tap $((x + 10)) $((y + 10))
    sleep 3
  done
}
default_network() {
  echo "$(adb shell dumpsys connectivity | grep -m1 -o 'Active default network: [0-9]*' | tr -d '\r'); $(adb shell ip route get 10.0.2.2 | head -1 | tr -d '\r')" || true
}

# One visit: the page's gestures, a shot, the app sent away to Settings and brought back, its return gesture, a shot.
# `change` and its mutant `unwired`: Wi-Fi off once the first frame has landed, on again after the gestures. `ended` and its
# mutant `dead-ask`: the view's server ended (SIGTERM) once the first frame has landed and started again at once. `exact-down`
# and its mutant `dial-awaited` (each round): the exact series' server ended before the lossless press, started again at the next visit.
# `refused` and its mutant `wait-on-writes` (refused_visit): a view server with no series, which accepts each session and closes it.
visit() {
  local round=$1 name=$2 page=$3 before back change=null start=$(date +%s)
  shift 3
  local stem="$LABEL-$round-$name"
  STEM=$stem
  kill -0 "${SERVED[exact]}" 2>/dev/null || serve_series exact "$EXACT_PORT" --series "$EXACT"
  adb shell svc wifi enable
  adb shell am force-stop "$PKG"
  local by="$ROOT/target/release/series-server"
  [[ $name != unkeyed-* ]] || by=${UNKEYED:?}
  if [[ -n ${VISITS:-}${HIDDEN:-} || ${SERVED_BY[view]} != "$by" ]]; then
    kill -CONT "${SERVED[view]}" 2>/dev/null || true
    kill -TERM "${SERVED[view]}" && wait "${SERVED[view]}" || true
    serve_series view "$VIEW_PORT" --series "$VIEW" "$by"
  fi
  clear_dialogs
  adb shell run-as "$PKG" sh -c "'rm -f files/*'" || true
  adb logcat -c || true
  adb shell "am start -W -n $PKG/.WholeActivity --es page '$page' --es wtExact https://$WT_HOST:$EXACT_PORT/ $*" >/dev/null
  if [[ $name == change || $name == unwired ]]; then
    local filling off
    filling=$(wait_for filling 240 0.2)
    local was
    was=$(default_network)
    off=$(adb shell date +%s%3N | tr -d '\r')
    adb shell svc wifi disable
    sleep 3
    change=$(printf '{"filling": %s, "wifiOffMs": %s, "before": "%s", "after": "%s"}' "$filling" "$off" "$was" "$(default_network)")
  elif [[ $name == ended || $name == dead-ask || $name == restarted* || $name == killed* || $name == unkeyed-* ]]; then
    local filling at up
    filling=$(wait_for filling 240 0.2)
    at=$(adb shell date +%s%3N | tr -d '\r')
    kill "-$([[ $name == *killed* ]] && echo KILL || echo TERM)" "${SERVED[view]}" && wait "${SERVED[view]}" || true
    [[ $name != *-gap ]] || sleep 2
    STEM="$stem restarted" serve_series view "$VIEW_PORT" --series "$VIEW" "${SERVED_BY[view]}"
    up=$(adb shell date +%s%3N | tr -d '\r')
    change=$(printf '{"filling": %s, "serverEndMs": %s, "serverUpMs": %s}' "$filling" "$at" "$up")
  elif [[ $name == exact-down || $name == dial-awaited ]]; then
    local down at
    down=$(wait_for exactdown 420 0.2)
    at=$(adb shell date +%s%3N | tr -d '\r')
    kill -TERM "${SERVED[exact]}" && wait "${SERVED[exact]}" || true
    change=$(printf '{"exactDown": %s, "serverEndMs": %s}' "$down" "$at")
  elif [[ $name == *-owed ]]; then
    local filling at
    filling=$(wait_for filling 240 0.2)
    at=$(date +%s%3N)
    kill -STOP "${SERVED[view]}"
    change=$(printf '{"filling": %s, "serverStoppedMs": %s}' "$filling" "$at")
  fi
  before=$(wait_for before 420)
  [[ $change != *wifiOffMs* ]] || adb shell svc wifi enable
  sleep 1
  shoot "$stem" before
  if [[ $before == '"ended"' || $before == '"timeout"' ]]; then
    adb logcat -d >"$OUT/logs/$stem.logcat" 2>&1 || true
    printf '{"system": "android", "runtime": "%s", "round": %s, "visit": "%s", "args": "%s", "start": %s, "end": %s, "change": %s, "before": %s, "return": null}\n' \
      "$LABEL" "$round" "$name" "$*" "$start" "$(date +%s)" "$change" "$before" >>"$OUT/rows.jsonl"
    echo "$stem: $before"
    return
  fi
  if [[ -n ${HIDDEN:-} ]]; then
    change=$(away "$stem" "$name" "$change")
  else
    adb shell am start -W -a android.settings.SETTINGS >/dev/null
    sleep 10
  fi
  adb shell "am start -W -n $PKG/.WholeActivity" >/dev/null
  back=$(wait_for return 120)
  sleep 1
  shoot "$stem" return
  adb logcat -d >"$OUT/logs/$stem.logcat" 2>&1 || true
  adb shell am force-stop "$PKG"
  printf '{"system": "android", "runtime": "%s", "round": %s, "visit": "%s", "args": "%s", "start": %s, "end": %s, "change": %s, "before": %s, "return": %s}\n' \
    "$LABEL" "$round" "$name" "$*" "$start" "$(date +%s)" "$change" "$before" "$back" >>"$OUT/rows.jsonl"
  echo "$stem: $(head -c 160 <<<"$before")"
}

# Sends the app away by the home key or the screen's sleep for HIDDEN seconds, the process's adj, state and freeze to
# OUT/logs/STEM.proc every 5 s; wakes the screen, lets a stopped view server go on, and prints the visit's change with the times, host ms.
away() {
  local stem=$1 name=$2 change=$3 left end pid
  pid=$(adb shell pidof "$PKG" | tr -d '\r')
  left=$(date +%s%3N)
  if [[ $name == screen-off* ]]; then adb shell input keyevent KEYCODE_SLEEP; else adb shell input keyevent KEYCODE_HOME; fi
  end=$(( left / 1000 + HIDDEN ))
  while (( $(date +%s) < end )); do
    printf '%s %s %s\n' "$(date +%s%3N)" "$(adb shell dumpsys activity processes "$PKG" | grep -o ' cur=[0-9-]*\|curProcState=[0-9]*\|isFrozen=[a-z]*' | tr '\n' ' ')" \
      "cgroupFreeze=$(adb shell "cat /sys/fs/cgroup/uid_*/pid_$pid/cgroup.freeze" 2>/dev/null | tr -d '\r')" \
      >>"$OUT/logs/$stem.proc"
    sleep 5
  done
  if [[ $name == screen-off* ]]; then adb shell input keyevent KEYCODE_WAKEUP; adb shell wm dismiss-keyguard; fi
  kill -CONT "${SERVED[view]}" 2>/dev/null || true
  printf '{"how": "%s", "pid": "%s", "leftMs": %s, "backMs": %s, "before": %s}' "$name" "$pid" "$left" "$(date +%s%3N)" "$change"
}

refused_visit() {
  local round=$1 name=$2 start=$(date +%s) got
  STEM="$LABEL-$round-$name"
  kill -TERM "${SERVED[view]}" && wait "${SERVED[view]}" || true
  mkdir -p "$OUT/host/no-series"
  serve_series view "$VIEW_PORT" --root "$OUT/host/no-series"
  adb shell am force-stop "$PKG"
  clear_dialogs
  adb shell run-as "$PKG" sh -c "'rm -f files/*'" || true
  adb logcat -c || true
  adb shell "am start -W -n $PKG/.WholeActivity --es page '&refused=1' --es wtExact https://$WT_HOST:$EXACT_PORT/" >/dev/null
  got=$(wait_for refused 60)
  adb logcat -d >"$OUT/logs/$STEM.logcat" 2>&1 || true
  adb shell am force-stop "$PKG"
  kill -TERM "${SERVED[view]}" && wait "${SERVED[view]}" || true
  serve_series view "$VIEW_PORT" --series "$VIEW"
  printf '{"system": "android", "runtime": "%s", "round": %s, "visit": "%s", "args": "", "start": %s, "end": %s, "refused": %s}\n' \
    "$LABEL" "$round" "$name" "$start" "$(date +%s)" "$got" >>"$OUT/rows.jsonl"
  echo "$STEM: $(head -c 160 <<<"$got")"
}

if [[ -n ${HIDDEN:-} ]]; then
  adb shell locksettings set-disabled true >/dev/null || true
  adb shell settings put system screen_off_timeout 1800000
  # The emulator's datagrams reach this host's loopback from its own sockets: what arrives at, and leaves, the view's port.
  sudo -n tcpdump -i lo -n -tt -l udp port "$VIEW_PORT" >"$OUT/host/udp.txt" 2>"$OUT/host/tcpdump.log" &
  sleep 2
  for round in $(seq "$ROUNDS"); do
    order=$(python3 -c 'import random, sys; v = sys.argv[2:]; random.Random(sys.argv[1]).shuffle(v); print(*v)' "hidden-$round" home screen-off home-owed screen-off-owed screen-off-unchecked-owed)
    echo "round $round: $order"
    for name in $order; do
      adb install -r "$OUT/build/$([[ $name == *unchecked* ]] && echo shown-unchecked || echo fix).apk" >/dev/null
      visit "$round" "$name" "$([[ $name != *-owed ]] || echo '&owed=1')"
    done
  done
elif [[ -n ${VISITS:-} ]]; then
  for round in $(seq "$ROUNDS"); do
    order=$(python3 -c 'import random, sys; v = sys.argv[2:]; random.Random(sys.argv[1]).shuffle(v); print(*v)' "restart-$round" $VISITS)
    echo "round $round: $order"
    for name in $order; do visit "$round" "$name" "&ended=1"; done
  done
else
  for round in $(seq "$ROUNDS"); do
    visit "$round" whole ""
    visit "$round" on-demand "&preset=on-demand"
    visit "$round" change "&change=1"
    visit "$round" ended "&ended=1"
    visit "$round" exact-down "&preset=on-demand&exactdown=1"
    adb install -r "$OUT/build/dial-awaited.apk" >/dev/null
    visit "$round" dial-awaited "&preset=on-demand&exactdown=1"
    adb install -r "$OUT/build/fix.apk" >/dev/null
    refused_visit "$round" refused
    if [[ $round == 1 ]]; then
      visit "$round" opaque "" --ez opaque true
      visit "$round" drop "" --ei drop 3
      visit "$round" unwired "&change=1" --ez unwired true
    fi
  done
  git -C "$ROOT" apply "$HERE/../whole/dead-ask.patch"
  install_app
  visit 1 dead-ask "&ended=1"
  git -C "$ROOT" apply -R "$HERE/../whole/dead-ask.patch"
  git -C "$ROOT" apply "$HERE/../whole/wait-on-writes.patch"
  install_app
  refused_visit 1 wait-on-writes
  git -C "$ROOT" apply -R "$HERE/../whole/wait-on-writes.patch"
fi
cp "$SITE/index.diff" "$SITE.files" "$OUT/" 2>/dev/null || true
status=0
if [[ -n ${HIDDEN:-} ]]; then
  sudo -n pkill -INT -x tcpdump || true
  sleep 1
  python3 -I "$HERE/../whole/hidden.py" "$OUT" || status=$?
  exit "$status"
fi
python3 -I "$HERE/../whole/verdict.py" "$OUT" || status=$?
exit "$status"
