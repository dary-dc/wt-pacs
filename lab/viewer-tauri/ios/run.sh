#!/usr/bin/env bash
# Every visit of docs/native/evidence/viewer-in-app-shell.md in the Tauri app on each simulator runtime, on Tauri's
# own scheme, rows to OUT/rows.jsonl.
#   lab/viewer-tauri/ios/run.sh SERIES.sbnd METADATA.json RUNTIME...   macOS with Xcode and xcodegen; TAURI= the tauri
#   command; series-server, loopback-relay and client/transport/ts/dist/ws-session.js built; OPENSSL= an OpenSSL 3
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
APP="$(cd "$HERE/.." && pwd)"
ROOT="$(cd "$APP/../.." && pwd)"
SBND=$1 METADATA=$2
shift 2
RUNTIMES=("$@")
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-3}"
BUNDLE=net.wtpacs.viewertauri
# The page kept open after its check, so the cache's trailing writes land (client/transport/cache.js `write`).
LINGER=15
mkdir -p "$OUT"
: >"$OUT/rows.jsonl"

source "$ROOT/lab/viewer-shell/serve.sh"
DEVICES=()
trap 'kill "${SERVED[@]}" 2>/dev/null || true; for d in "${DEVICES[@]:-}"; do [[ -n $d ]] && xcrun simctl delete "$d" || true; done' EXIT
serve "$SBND" "$METADATA" "$OUT/host"

rm -rf "$APP/site" && cp -R "$SITE" "$APP/site"
(cd "$APP" && { [[ -d gen/apple ]] || $TAURI ios init --ci; } && $TAURI ios build --ci --debug --no-sign --target aarch64-sim)
app="$OUT/build/viewer-tauri.app"
rm -rf "$app" && mkdir -p "$OUT/build" && cp -R "$(find "$APP/gen/apple/build" -name '*.app' -type d | head -1)" "$app"
codesign --force --sign - "$app"

for runtime in "${RUNTIMES[@]}"; do
  d=$(xcrun simctl create "tauri-$runtime" "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$runtime")
  DEVICES+=("$d")
  xcrun simctl boot "$d"
  xcrun simctl bootstatus "$d" -b >/dev/null
done

fresh() { xcrun simctl uninstall "$1" "$BUNDLE" || true; xcrun simctl install "$1" "$app"; }
documents() { echo "$(xcrun simctl get_app_container "$1" "$BUNDLE" data)/Documents"; }

# Waits up to $3 seconds for the app's Documents/$2.json and prints it, or its last progress as a timeout.
wait_for() {
  local file="$(documents "$1")/$2.json" got
  for _ in $(seq "$3"); do
    if [[ -s $file ]]; then cat "$file"; return; fi
    sleep 1
  done
  got=$(cat "$(documents "$1")/progress.json" 2>/dev/null || true)
  [[ $got == '{'* ]] || got=null
  echo "{\"timeout\": $got}"
}

# One visit: check (the page's own check) or return (drive.js's steps, the app sent away and brought back between them).
visit() {
  local d=$1 runtime=$2 round=$3 name=$4 kind=$5 page=$6 result start=$(date +%s) docs
  docs=$(documents "$d")
  mkdir -p "$docs" && rm -f "$docs"/{check,before,return,progress}.json
  printf '{"page": "%s", "visit": "%s", "serve": "scheme"}' "$page" "$kind" >"$docs/visit.json"
  xcrun simctl launch --terminate-running-process "$d" "$BUNDLE" >/dev/null
  if [[ $kind == check ]]; then
    result=$(wait_for "$d" check 420)
    sleep "$LINGER"
  else
    local before away
    before=$(wait_for "$d" before 240)
    xcrun simctl launch "$d" com.apple.Preferences >/dev/null
    sleep 15
    away=$(xcrun simctl launch "$d" "$BUNDLE" 2>&1 || true)
    result=$(printf '{"before": %s, "relaunch": %s, "return": %s}' "$before" "$(python3 -I -c 'import json,sys; print(json.dumps(sys.argv[1]))' "$away")" "$(wait_for "$d" return 60)")
  fi
  xcrun simctl terminate "$d" "$BUNDLE" || true
  printf '{"system": "ios", "runtime": "%s tauri-scheme", "link": "ws", "round": %s, "visit": "%s", "start": %s, "end": %s, "result": %s}\n' \
    "$runtime" "$round" "$name" "$start" "$(date +%s)" "$result" >>"$OUT/rows.jsonl"
  echo "$runtime round $round $name: $(head -c 200 <<<"$result")"
}

CHECK="/client/viewer/index.html?check=1&deadline=300"
for round in $(seq "$ROUNDS"); do
  for k in "${!RUNTIMES[@]}"; do
    d=${DEVICES[$k]} r=${RUNTIMES[$k]}
    fresh "$d"
    visit "$d" "$r" "$round" first check "$CHECK"
    visit "$d" "$r" "$round" again check "$CHECK"
    fresh "$d"
    visit "$d" "$r" "$round" return return "/client/viewer/index.html?preset=on-demand"
  done
done
python3 -I "$ROOT/lab/viewer-shell/verdict.py" "$OUT/rows.jsonl"
