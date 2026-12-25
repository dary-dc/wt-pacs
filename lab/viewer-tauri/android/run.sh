#!/usr/bin/env bash
# Every visit of docs/native/evidence/viewer-in-app-shell.md in the Tauri app on the booted emulator, once per way of
# serving the page, rows appended to OUT/rows.jsonl.
#   lab/viewer-tauri/android/run.sh SERIES.sbnd METADATA.json WEBVIEW_LABEL SERVE...   SERVE: scheme, localhost or localhost-serial;
#   adb on PATH; TAURI= the tauri command; series-server, loopback-relay and client/transport/ts/dist/ws-session.js built
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
APP="$(cd "$HERE/.." && pwd)"
ROOT="$(cd "$APP/../.." && pwd)"
SBND=$1 METADATA=$2 LABEL=$3
shift 3
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-3}"
PKG=net.wtpacs.viewertauri
# The page kept open after its check, so the cache's trailing writes land (client/transport/cache.js `write`).
LINGER=15

source "$ROOT/lab/viewer-shell/serve.sh"
trap 'kill "${SERVED[@]}" 2>/dev/null || true; wait "${SERVED[@]}" 2>/dev/null || true; adb reverse --remove-all || true' EXIT
serve "$SBND" "$METADATA" "$OUT/host-$LABEL"
# Refused now and then, "cannot bind listener: Address already in use" (setup run 4), so asked again.
for _ in 1 2 3 4 5 6 7 8 9 10; do adb reverse "tcp:$RELAY_PORT" "tcp:$RELAY_PORT" && break; sleep 3; done

apk="$OUT/build/viewer-tauri.apk"
if [[ ! -f $apk ]]; then
  rm -rf "$APP/site" && cp -R "$SITE" "$APP/site"
  (cd "$APP" && [[ -d gen/android ]] || $TAURI android init --ci)
  cp "$HERE/MainActivity.kt" "$APP/gen/android/app/src/main/java/net/wtpacs/viewertauri/MainActivity.kt"
  # The allowlist's API (WebViewCompat.getProfile ... setCrossOriginIsolatedAllowlist), as lab/viewer-shell/android has it.
  sed -i 's|androidx.webkit:webkit:[0-9.a-z-]*|androidx.webkit:webkit:1.19.0-alpha04|' "$APP/gen/android/app/build.gradle.kts"
  (cd "$APP" && $TAURI android build --ci --debug --apk --target x86_64)
  mkdir -p "$OUT/build" && cp "$(find "$APP/gen/android/app/build/outputs/apk" -name '*.apk' | head -1)" "$apk"
fi
adb install -r "$apk" >/dev/null

# Waits up to $2 seconds for the app's $1.json and prints it, or its last progress as a timeout.
wait_for() {
  local got
  for _ in $(seq "$2"); do
    got=$(adb exec-out run-as "$PKG" cat "$1.json" 2>/dev/null || true)
    if [[ $got == '{'* ]]; then echo "$got"; return; fi
    sleep 1
  done
  got=$(adb exec-out run-as "$PKG" cat progress.json 2>/dev/null || true)
  [[ $got == '{'* ]] || got=null
  echo "{\"timeout\": $got}"
}

# One visit: check (the page's own check) or return (drive.js's steps, the app sent home and brought back between them).
visit() {
  local serve=$1 round=$2 name=$3 kind=$4 page=$5 result asked
  adb shell run-as "$PKG" rm -f check.json before.json return.json progress.json
  asked=$(printf '{"page": "%s", "visit": "%s", "serve": "%s"}' "$page" "$kind" "$serve" | base64 -w0)
  adb shell "run-as $PKG sh -c 'echo $asked | base64 -d > visit.json'"
  adb shell "am start -W -S -n $PKG/.MainActivity" >/dev/null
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
  printf '{"system": "android", "runtime": "%s tauri-%s", "link": "ws", "round": %s, "visit": "%s", "result": %s}\n' \
    "$LABEL" "$serve" "$round" "$name" "$result" >>"$OUT/rows.jsonl"
  echo "$LABEL $serve round $round $name: $(head -c 200 <<<"$result")"
}

CHECK="/client/viewer/index.html?check=1&deadline=300"
# Each round's order of the ways of serving, from SEED (docs/native/evidence/viewer-in-tauri.md §The arms).
order() { python3 -I -c 'import random, sys; r = random.Random(f"{sys.argv[1]}-{sys.argv[2]}"); a = sys.argv[3:]; r.shuffle(a); print(*a)' "${SEED:-1224}" "$@"; }
declare -A STOPPED=()
for round in $(seq "$ROUNDS"); do
  for serve in $(order "$round" "$@"); do
    [[ -z ${STOPPED[$serve]:-} ]] || continue
    adb shell pm clear "$PKG" >/dev/null
    visit "$serve" "$round" first check "$CHECK"
    # A first visit that never reports will not report on a repeat: that way of serving stops, its row kept.
    if tail -1 "$OUT/rows.jsonl" | grep -q '"result": {"timeout"'; then STOPPED[$serve]=1; continue; fi
    visit "$serve" "$round" again check "$CHECK"
    adb shell pm clear "$PKG" >/dev/null
    visit "$serve" "$round" return return "/client/viewer/index.html?preset=on-demand"
  done
done
