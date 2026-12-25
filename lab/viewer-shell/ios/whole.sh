#!/usr/bin/env bash
# The visits of docs/native/evidence/under-page-whole.md on each simulator runtime: rows to OUT/rows.jsonl, the screen
# and the painter's read-back at each mark to OUT/shots/, the verdict to OUT/verdict.json.
#   lab/viewer-shell/ios/whole.sh VIEW.sbnd VIEW.metadata.json EXACT.sbnd EXACT.metadata.json REV RUNTIME...
# macOS with Xcode; series-server built; BUILD= decode.sh's build; OPENSSL= an OpenSSL 3
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
VIEW=$1 VIEW_META=$2 EXACT=$3 EXACT_META=$4 REV=$5
shift 5
RUNTIMES=("$@")
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-3}"
BUNDLE=net.wtpacs.whole
VIEW_PORT=4433 EXACT_PORT=4434
OPENSSL="${OPENSSL:-openssl}"
mkdir -p "$OUT/shots" "$OUT/build" "$OUT/logs" "$OUT/host"
: >"$OUT/rows.jsonl"

"$OPENSSL" req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$OUT/host/key.pem" -out "$OUT/host/cert.pem" -days 2 -nodes \
  -subj '/CN=localhost' -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1' 2>/dev/null
HASH="$("$OPENSSL" x509 -in "$OUT/host/cert.pem" -outform DER | "$OPENSSL" dgst -sha256 | awk '{print $NF}')"
SERVED=() DEVICES=()
trap 'kill "${SERVED[@]}" 2>/dev/null || true; for d in "${DEVICES[@]:-}"; do [[ -n $d ]] && xcrun simctl delete "$d" || true; done' EXIT
for s in "view $VIEW $VIEW_PORT" "exact $EXACT $EXACT_PORT"; do
  read -r name sbnd port <<<"$s"
  NO_COLOR=1 "$ROOT/target/release/series-server" --port "$port" --series "$sbnd" --raw-quic --cert-pem "$OUT/host/cert.pem" \
    --key-pem "$OUT/host/key.pem" >"$OUT/host/$name.out" 2>"$OUT/host/$name.log" &
  SERVED+=($!)
  until grep -q '^cert_sha256=' "$OUT/host/$name.out"; do kill -0 "${SERVED[${#SERVED[@]}-1]}" || { cat "$OUT/host/$name.log"; exit 1; }; sleep 0.2; done
done
EXACT_ID="$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["exactSeries"])' "$VIEW_META")"
SITE="$OUT/site"
"$HERE/../whole/site.sh" "$REV" "$SITE" "$VIEW_META" "$EXACT_ID" "$EXACT_META" "https://127.0.0.1:$VIEW_PORT/" "$HASH"

rustup target add aarch64-apple-ios-sim >/dev/null
(cd "$ROOT/lab" && INGEST_BUILD="${BUILD:?}" cargo rustc -q --release --target aarch64-apple-ios-sim -p app-painter \
  -- --print native-static-libs 2>"$OUT/build/rustc.txt") || { cat "$OUT/build/rustc.txt"; exit 1; }
read -ra LIBS <<<"$(sed -n 's/.*native-static-libs: //p' "$OUT/build/rustc.txt" | tail -1)"

app="$OUT/build/Whole.app"
rm -rf "$app" && mkdir -p "$app"
python3 -I - "$app/Info.plist" "$BUNDLE" <<'PY'
import plistlib, sys
path, bundle = sys.argv[1:]
plistlib.dump({"CFBundleIdentifier": bundle, "CFBundleExecutable": "Whole", "CFBundleName": "Whole",
               "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.0", "CFBundleVersion": "1",
               "CFBundleSupportedPlatforms": ["iPhoneSimulator"], "MinimumOSVersion": "17.0", "UIDeviceFamily": [1],
               "LSRequiresIPhoneOS": True, "UILaunchScreen": {},
               "NSAppTransportSecurity": {"NSAllowsLocalNetworking": True}}, open(path, "wb"))
PY
xcrun --sdk iphonesimulator swiftc -O -parse-as-library -target arm64-apple-ios17.0-simulator \
  -import-objc-header "$ROOT/lab/app-painter/app_painter.h" "$HERE/Whole.swift" \
  "$ROOT/target/aarch64-apple-ios-sim/release/libapp_painter.a" "${LIBS[@]}" -o "$app/Whole"
cp -R "$SITE" "$app/site"
codesign --force --sign - "$app"

for runtime in "${RUNTIMES[@]}"; do
  d=$(xcrun simctl create "whole-$runtime" "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$runtime")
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
    if ! pgrep -qf 'Whole\.app/Whole'; then echo '"ended"'; return; fi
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
  local d=$1 runtime=$2 round=$3 name=$4 page=$5 before back start=$(date +%s)
  shift 5
  local stem="$runtime-$round-$name"
  # The last visit's files go before the launch: the app's own removal can come after wait_for's first read.
  rm -f "$(documents "$d")"/*.json "$(documents "$d")"/*.rgba
  xcrun simctl launch --terminate-running-process --stdout="$OUT/logs/$stem.out" --stderr="$OUT/logs/$stem.err" \
    "$d" "$BUNDLE" --visit "$name" --page "$page" --exact "https://127.0.0.1:$EXACT_PORT/" "$@" >/dev/null
  before=$(wait_for "$d" before 420)
  sleep 1
  shoot "$d" "$stem" before
  if [[ $before == '"ended"' || $before == '"timeout"' ]]; then
    cp ~/Library/Logs/DiagnosticReports/Whole-*.ips "$OUT/logs/" 2>/dev/null || true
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
    visit "$d" "$r" "$round" whole ""
    visit "$d" "$r" "$round" on-demand "&preset=on-demand"
    if [[ $round == 1 ]]; then
      visit "$d" "$r" "$round" opaque "" --opaque
      visit "$d" "$r" "$round" drop "" --drop 3
    fi
  done
done
cp "$SITE/index.diff" "$SITE.files" "$OUT/" 2>/dev/null || true
status=0
python3 -I "$HERE/../whole/verdict.py" "$OUT" || status=$?
exit "$status"
