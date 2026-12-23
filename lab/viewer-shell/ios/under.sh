#!/usr/bin/env bash
# The visits of docs/native/evidence/paint-under-page.md on each simulator runtime: rows to OUT/rows.jsonl, the
# screen and the painter's read-back at each mark to OUT/shots/, the verdict to OUT/verdict.json.
#   lab/viewer-shell/ios/under.sh SERIES.sbnd METADATA.json RUNTIME...   macOS with Xcode; series-server and
#   loopback-relay built; BUILD= decode.sh's build; OPENSSL= an OpenSSL 3
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2
shift 2
RUNTIMES=("$@")
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-2}"
BUNDLE=net.wtpacs.under
mkdir -p "$OUT/shots" "$OUT/build" "$OUT/logs"
: >"$OUT/rows.jsonl"

source "$HERE/../serve.sh"
DEVICES=()
trap 'kill "${SERVED[@]}" 2>/dev/null || true; for d in "${DEVICES[@]:-}"; do [[ -n $d ]] && xcrun simctl delete "$d" || true; done' EXIT
serve "$SBND" "$METADATA" "$OUT/host"
mkdir -p "$SITE/lab/viewer-shell"
cp -R "$ROOT/lab/viewer-shell/under" "$SITE/lab/viewer-shell/"

rustup target add aarch64-apple-ios-sim >/dev/null
(cd "$ROOT/lab" && INGEST_BUILD="${BUILD:?}" cargo rustc -q --release --target aarch64-apple-ios-sim -p app-painter \
  -- --print native-static-libs 2>"$OUT/build/rustc.txt") || { cat "$OUT/build/rustc.txt"; exit 1; }
read -ra LIBS <<<"$(sed -n 's/.*native-static-libs: //p' "$OUT/build/rustc.txt" | tail -1)"

app="$OUT/build/Under.app"
rm -rf "$app" && mkdir -p "$app"
python3 -I - "$app/Info.plist" "$BUNDLE" <<'PY'
import plistlib, sys
path, bundle = sys.argv[1:]
plistlib.dump({"CFBundleIdentifier": bundle, "CFBundleExecutable": "Under", "CFBundleName": "Under",
               "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.0", "CFBundleVersion": "1",
               "CFBundleSupportedPlatforms": ["iPhoneSimulator"], "MinimumOSVersion": "17.0", "UIDeviceFamily": [1],
               "LSRequiresIPhoneOS": True, "UILaunchScreen": {},
               "NSAppTransportSecurity": {"NSAllowsLocalNetworking": True}}, open(path, "wb"))
PY
xcrun --sdk iphonesimulator swiftc -O -parse-as-library -target arm64-apple-ios17.0-simulator \
  -import-objc-header "$ROOT/lab/app-painter/app_painter.h" "$HERE/Under.swift" \
  "$ROOT/target/aarch64-apple-ios-sim/release/libapp_painter.a" "${LIBS[@]}" -o "$app/Under"
cp -R "$SITE" "$app/site"
codesign --force --sign - "$app"

for runtime in "${RUNTIMES[@]}"; do
  d=$(xcrun simctl create "under-$runtime" "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$runtime")
  DEVICES+=("$d")
  xcrun simctl boot "$d"
  xcrun simctl bootstatus "$d" -b >/dev/null
  xcrun simctl install "$d" "$app"
done

documents() { echo "$(xcrun simctl get_app_container "$1" "$BUNDLE" data)/Documents"; }

# Waits up to $3 seconds for the app's Documents/$2.json and prints it, or "timeout" (or "ended" once the app is gone).
wait_for() {
  local file="$(documents "$1")/$2.json" end=$(( $(date +%s) + $3 ))
  while (( $(date +%s) < end )); do
    if [[ -s $file ]]; then cat "$file"; return; fi
    if ! pgrep -qf 'Under\.app/Under'; then echo '"ended"'; return; fi
    sleep 2
  done
  echo '"timeout"'
}

# The screen as the simulator shows it beside the frame the painter read back, at the mark $5.
shoot() {
  local d=$1 stem=$2 mark=$3
  xcrun simctl io "$d" screenshot --type=bmp "$OUT/shots/$stem-$mark.bmp" >/dev/null 2>&1 || true
  cp "$(documents "$d")/$mark.rgba" "$OUT/shots/$stem-$mark.rgba" 2>/dev/null || true
}

# One visit: the page's gestures, a shot, the app sent away and brought back, its return gesture, a shot.
visit() {
  local d=$1 runtime=$2 round=$3 name=$4 before back start=$(date +%s)
  shift 4
  local stem="$runtime-$round-$name"
  # The last visit's files go before the launch: the app's own removal can come after wait_for's first read.
  rm -f "$(documents "$d")"/*.json "$(documents "$d")"/*.rgba
  xcrun simctl launch --terminate-running-process --stdout="$OUT/logs/$stem.out" --stderr="$OUT/logs/$stem.err" \
    "$d" "$BUNDLE" --visit "$name" "$@" >/dev/null
  before=$(wait_for "$d" before 420)
  sleep 1
  shoot "$d" "$stem" before
  if [[ $before == '"ended"' || $before == '"timeout"' ]]; then
    cp ~/Library/Logs/DiagnosticReports/Under-*.ips "$OUT/logs/" 2>/dev/null || true
    printf '{"system": "ios", "runtime": "%s", "round": %s, "visit": "%s", "args": "%s", "start": %s, "end": %s, "before": %s, "return": null}\n' \
      "$runtime" "$round" "$name" "$*" "$start" "$(date +%s)" "$before" >>"$OUT/rows.jsonl"
    echo "$stem: $before"
    return
  fi
  xcrun simctl launch "$d" com.apple.Preferences >/dev/null
  sleep 10
  xcrun simctl launch "$d" "$BUNDLE" >/dev/null 2>&1 || true
  back=$(wait_for "$d" return 60)
  sleep 1
  shoot "$d" "$stem" return
  xcrun simctl terminate "$d" "$BUNDLE" || true
  printf '{"system": "ios", "runtime": "%s", "round": %s, "visit": "%s", "args": "%s", "start": %s, "end": %s, "before": %s, "return": %s}\n' \
    "$runtime" "$round" "$name" "$*" "$start" "$(date +%s)" "$before" "$back" >>"$OUT/rows.jsonl"
  echo "$stem: $(head -c 160 <<<"$before")"
}

for round in $(seq "$ROUNDS"); do
  for k in "${!RUNTIMES[@]}"; do
    d=${DEVICES[$k]} r=${RUNTIMES[$k]}
    visit "$d" "$r" "$round" under
    if [[ $round == 1 ]]; then
      visit "$d" "$r" "$round" opaque --opaque
      visit "$d" "$r" "$round" drop --drop 3
    fi
  done
done
status=0
python3 -I "$HERE/under_verdict.py" "$OUT" || status=$?
# The read-back served the verdict; the screens are kept as PNG.
rm -f "$OUT"/shots/*.rgba
for f in "$OUT"/shots/*.bmp; do sips -s format png "$f" --out "${f%.bmp}.png" >/dev/null && rm "$f"; done
exit "$status"
