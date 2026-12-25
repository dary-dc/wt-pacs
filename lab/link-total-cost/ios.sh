#!/usr/bin/env bash
# The iOS arms of docs/app/evidence/link-total-cost.md (scheme, loopback) on one simulator, as android.sh runs
# Android's; the server and the relay on this Mac, whose processes the simulator's are.
#   lab/link-total-cost/ios.sh SERIES.sbnd METADATA.json RUNTIME   macOS with Xcode; series-server, loopback-relay and
#   client/transport/ts/dist/{ws,app}-session.js built; OPENSSL= an OpenSSL 3; ROUNDS= (5); BYTES= (1 GiB); ARMS=
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
SBND="$(realpath "$1")" METADATA="$(realpath "$2")" RUNTIME=$3
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS=${ROUNDS:-5} BYTES=${BYTES:-1073741824} ARMS=${ARMS:-scheme ws}
BUNDLE=net.wtpacs.viewershell DEADLINE=900 SEED=20261225

source "$ROOT/lab/viewer-shell/serve.sh"
DEVICE=
trap 'kill "${SERVED[@]}" 2>/dev/null || true; [[ -z $DEVICE ]] || xcrun simctl delete "$DEVICE" || true' EXIT
LINK=ws serve "$SBND" "$METADATA" "$OUT/host"

app="$OUT/build/Shell.app"
rm -rf "$app" && mkdir -p "$app"
python3 -I - "$app/Info.plist" "$BUNDLE" <<'PY'
import plistlib, sys
path, bundle = sys.argv[1:]
plistlib.dump({"CFBundleIdentifier": bundle, "CFBundleExecutable": "Shell", "CFBundleName": "Shell",
               "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.0", "CFBundleVersion": "1",
               "CFBundleSupportedPlatforms": ["iPhoneSimulator"], "MinimumOSVersion": "17.0", "UIDeviceFamily": [1],
               "LSRequiresIPhoneOS": True, "UILaunchScreen": {},
               "NSAppTransportSecurity": {"NSAllowsLocalNetworking": True}}, open(path, "wb"))
PY
xcrun --sdk iphonesimulator swiftc -O -parse-as-library -target "$(uname -m)-apple-ios17.0-simulator" \
  "$ROOT/lab/viewer-shell/ios/Shell.swift" "$ROOT/lab/viewer-shell/ios/Channels.swift" -o "$app/Shell"
cp -R "$SITE" "$app/site"
cp "$ROOT/lab/viewer-shell/drive.js" "$app/"
codesign --force --sign - "$app"

DEVICE=$(xcrun simctl create "link-cost-$RUNTIME" "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$RUNTIME")
xcrun simctl boot "$DEVICE"
xcrun simctl bootstatus "$DEVICE" -b >/dev/null
xcrun simctl install "$DEVICE" "$app"
{
  echo "runtime=$RUNTIME"
  echo "clk_tck=100"
  sw_vers | paste -sd' '
  sysctl -n machdep.cpu.brand_string hw.ncpu hw.memsize | paste -sd' '
} | tee "$OUT/device-arms.txt"

cost() {
  local file
  file="$(xcrun simctl get_app_container "$DEVICE" "$BUNDLE" data)/Documents/cost.json"
  for _ in $(seq "$1"); do
    if [[ -s $file ]]; then cat "$file"; return; fi
    sleep 1
  done
  echo '{"timeout": true}'
}

visit() {
  local round=$1 arm=$2 decode=$3 dir="$OUT/$1-$2-d$3" t0 got s
  mkdir -p "$dir"
  xcrun simctl terminate "$DEVICE" "$BUNDLE" 2>/dev/null || true
  rm -f "$(xcrun simctl get_app_container "$DEVICE" "$BUNDLE" data)/Documents/cost.json"
  touch "$dir/stop" && python3 -I "$HERE/sample_ios.py" "$dir/before.jsonl" "$dir/stop" Shell loopback-relay series-server
  rm -f "$dir/stop"
  python3 -I "$HERE/sample_ios.py" "$dir/samples.jsonl" "$dir/stop" Shell loopback-relay series-server &
  local sampler=$!
  t0=$(date +%s)
  xcrun simctl launch "$DEVICE" "$BUNDLE" --page "/lab/link-total-cost/index.html?arm=$arm&decode=$decode&bytes=$BYTES" --visit cost >/dev/null
  got=$(cost "$DEADLINE")
  s=$(($(date +%s) - t0))
  touch "$dir/stop" && wait "$sampler" || true
  xcrun simctl terminate "$DEVICE" "$BUNDLE" || true
  printf '{"order": "%s", "visit_s": %s, "result": %s}\n' "$ORDER" "$s" "$got" >"$dir/visit.json"
  echo "round $round $arm decode $decode: $(head -c 260 "$dir/visit.json")"
}

for round in $(seq "$ROUNDS"); do
  for decode in 0 1; do
    # shellcheck disable=SC2086
    ORDER=$(python3 -I -c "import random, sys; a = sys.argv[3:]; random.Random(int(sys.argv[1]) + 10 * int(sys.argv[2])).shuffle(a); print(' '.join(a))" \
      "$((SEED + round))" "$decode" $ARMS)
    for arm in $ORDER; do visit "$round" "$arm" "$decode"; done
  done
done
python3 -I "$HERE/read.py" "$OUT" "$SBND" Shell >"$OUT/rows.jsonl" 2>"$OUT/verdict.json" || true
cat "$OUT/verdict.json"
