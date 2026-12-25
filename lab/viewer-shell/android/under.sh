#!/usr/bin/env bash
# The visits of docs/native/evidence/paint-under-page.md on the booted emulator: rows to OUT/rows.jsonl, the screen
# and the painter's read-back at each mark to OUT/shots/, the verdict to OUT/verdict.json.
#   lab/viewer-shell/android/under.sh SERIES.sbnd METADATA.json LABEL   adb on PATH; GRADLE= the gradle command;
#   NDK= the Android NDK; BUILD= decode.sh's build; series-server and loopback-relay built
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2 LABEL=$3
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-3}"
PKG=net.wtpacs.viewershell
# The emulator's alias for this host's loopback, where series-server listens.
WT_HOST=10.0.2.2
mkdir -p "$OUT/shots" "$OUT/build/jni/x86_64" "$OUT/logs"
: >"$OUT/rows.jsonl"

source "$HERE/../serve.sh"
trap 'kill "${SERVED[@]}" 2>/dev/null || true' EXIT
serve "$SBND" "$METADATA" "$OUT/host"
mkdir -p "$SITE/lab/viewer-shell"
cp -R "$ROOT/lab/viewer-shell/under" "$SITE/lab/viewer-shell/"

BIN="${NDK:?}/toolchains/llvm/prebuilt/linux-x86_64/bin"
rustup target add x86_64-linux-android >/dev/null
(cd "$ROOT/lab" && INGEST_BUILD="${BUILD:?}" CARGO_TARGET_X86_64_LINUX_ANDROID_LINKER="$BIN/x86_64-linux-android26-clang" \
  CC_x86_64_linux_android="$BIN/x86_64-linux-android26-clang" AR_x86_64_linux_android="$BIN/llvm-ar" \
  cargo rustc -q --release --target x86_64-linux-android -p app-painter --crate-type cdylib 2>"$OUT/build/rustc.txt") \
  || { cat "$OUT/build/rustc.txt"; exit 1; }
cp "$ROOT/target/x86_64-linux-android/release/libapp_painter.so" "$OUT/build/jni/x86_64/"
(cd "$HERE" && SITE="$SITE" JNI="$OUT/build/jni" $GRADLE assembleDebug)
adb install -r "$HERE/app/build/outputs/apk/debug/app-debug.apk" >/dev/null
# Android's first-time notice for the hidden bars dims the screen over the picture: marked seen.
adb shell settings put secure immersive_mode_confirmations confirmed
# A system dialog (an emulator's "System UI isn't responding") dims the whole screen: not shown.
adb shell settings put global hide_error_dialogs 1

# Waits up to $2 seconds for the app's files/$1.json and prints it, or "timeout" (or "ended" once the app is gone).
wait_for() {
  local got end=$(( $(date +%s) + $2 ))
  while (( $(date +%s) < end )); do
    got=$(adb exec-out run-as "$PKG" cat "files/$1.json" 2>/dev/null || true)
    if [[ $got == '{'* ]]; then echo "$got"; return; fi
    [[ -n "$(adb shell pidof "$PKG" | tr -d '\r')" ]] || { echo '"ended"'; return; }
    sleep 2
  done
  echo '"timeout"'
}

# The screen as the emulator shows it beside the frame the painter read back, at the mark $3.
shoot() {
  adb shell dumpsys window | grep -m1 mCurrentFocus | tr -d '\r' >"$OUT/shots/$1-$2.focus.txt" || true
  adb exec-out screencap >"$OUT/shots/$1-$2.raw" || true
  adb exec-out run-as "$PKG" cat "files/$2.rgba" >"$OUT/shots/$1-$2.rgba" 2>/dev/null || rm -f "$OUT/shots/$1-$2.rgba"
}

# A dialog already up (the emulator's "System UI isn't responding", shown before error dialogs were hidden) answered "Wait".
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

# One visit: the page's gestures, a shot, the app sent away to Settings and brought back, its return gesture, a shot.
visit() {
  local round=$1 name=$2 before back start=$(date +%s)
  shift 2
  local stem="$LABEL-$round-$name"
  adb shell am force-stop "$PKG"
  clear_dialogs
  adb shell run-as "$PKG" sh -c "'rm -f files/*'" || true
  adb logcat -c || true
  adb shell "am start -W -n $PKG/.UnderActivity --es wt https://$WT_HOST:$SERVER_PORT/ $*" >/dev/null
  before=$(wait_for before 420)
  sleep 1
  shoot "$stem" before
  if [[ $before == '"ended"' || $before == '"timeout"' ]]; then
    adb logcat -d >"$OUT/logs/$stem.logcat" 2>&1 || true
    printf '{"system": "android", "runtime": "%s", "round": %s, "visit": "%s", "args": "%s", "start": %s, "end": %s, "before": %s, "return": null}\n' \
      "$LABEL" "$round" "$name" "$*" "$start" "$(date +%s)" "$before" >>"$OUT/rows.jsonl"
    echo "$stem: $before"
    return
  fi
  adb shell am start -W -a android.settings.SETTINGS >/dev/null
  sleep 10
  adb shell "am start -W -n $PKG/.UnderActivity" >/dev/null
  back=$(wait_for return 60)
  sleep 1
  shoot "$stem" return
  adb logcat -d >"$OUT/logs/$stem.logcat" 2>&1 || true
  adb shell am force-stop "$PKG"
  printf '{"system": "android", "runtime": "%s", "round": %s, "visit": "%s", "args": "%s", "start": %s, "end": %s, "before": %s, "return": %s}\n' \
    "$LABEL" "$round" "$name" "$*" "$start" "$(date +%s)" "$before" "$back" >>"$OUT/rows.jsonl"
  echo "$stem: $(head -c 160 <<<"$before")"
}

for round in $(seq "$ROUNDS"); do
  visit "$round" under
  if [[ $round == 1 ]]; then
    visit "$round" opaque --ez opaque true
    visit "$round" drop --ei drop 3
  fi
done
status=0
python3 -I "$HERE/../ios/under_verdict.py" "$OUT" || status=$?
exit "$status"
