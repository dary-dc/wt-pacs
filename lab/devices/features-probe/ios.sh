#!/usr/bin/env bash
# Builds the iOS shell probe with the features page, runs each iOS route's load and its relaunch on each simulator
# runtime, rounds in a seeded order: ios.sh RUNTIME...   (macOS with Xcode; aioquic importable by python3;
# probe-host.test in the hosts file at a non-loopback address of the Mac). Rows land in out/rows.jsonl.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SHELL_PROBE="$HERE/../ios-shell-probe"
RUNTIMES=("$@")
OUT="${OUT:-$HERE/out}"
ROUNDS="${ROUNDS:-3}"
SEED=20261224
NET=https://probe-host.test:8443
BUNDLE=net.wtpacs.iosshellprobe
BUILD="$OUT/build"
mkdir -p "$BUILD"
: >"$OUT/rows.jsonl"

"$HERE/certs.sh" "$BUILD/certs"
"$HERE/page.sh" "$BUILD/page"
hash=$(python3 -I -c 'import sys, urllib.parse; print(urllib.parse.quote(sys.argv[1], safe=""))' "$(cat "$BUILD/certs/hash.txt")")

app="$BUILD/Probe.app"
mkdir -p "$app"
python3 -I - "$app/Info.plist" "$BUNDLE" <<'PY'
import plistlib, sys
path, bundle = sys.argv[1:]
plistlib.dump({"CFBundleIdentifier": bundle, "CFBundleExecutable": "Probe", "CFBundleName": "Probe",
               "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.0", "CFBundleVersion": "1",
               "CFBundleSupportedPlatforms": ["iPhoneSimulator"], "MinimumOSVersion": "17.0", "UIDeviceFamily": [1],
               "LSRequiresIPhoneOS": True, "UILaunchScreen": {}}, open(path, "wb"))
PY
xcrun --sdk iphonesimulator swiftc -O -parse-as-library -target "$(uname -m)-apple-ios17.0-simulator" \
  "$SHELL_PROBE/Probe.swift" -o "$app/Probe"
cp -R "$BUILD/page" "$app/page"
cp "$BUILD/certs/ca.der" "$app/"
codesign --force --sign - "$app"

python3 -I "$HERE/serve.py" "$BUILD/page" "$BUILD/certs/leaf.pem" "$BUILD/certs/leaf.key" 8443 "$OUT/rows.jsonl" &
SERVE=$!
python3 "$HERE/wt_server.py" "$BUILD/certs/leaf.pem" "$BUILD/certs/leaf.key" 8444 >"$OUT/wt.log" 2>&1 &
WT=$!
DEVICES=()
trap 'kill $SERVE $WT; for d in "${DEVICES[@]:-}"; do xcrun simctl delete "$d" || true; done' EXIT

for runtime in "${RUNTIMES[@]}"; do
  d=$(xcrun simctl create "features-$runtime" "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$runtime")
  DEVICES+=("$d")
  xcrun simctl boot "$d"
  xcrun simctl bootstatus "$d" -b >/dev/null
  xcrun simctl keychain "$d" add-root-cert "$BUILD/certs/ca.pem"
  xcrun simctl install "$d" "$app"
done

url_of() {
  case $1 in
    I-app | I-app-fullscreen) echo "probe://app/features.html" ;;
    I-net | safari) echo "$NET/features.html" ;;
    iso-probe) echo "probe://app/iso/features.html" ;;
    iso-tauri) echo "tauri://localhost/iso/features.html" ;;
    iso-capacitor) echo "capacitor://localhost/iso/features.html" ;;
    iso-https) echo "$NET/iso/features.html" ;;
  esac
}

cases_of() {
  case $1 in
    iso-*) echo "&cases=none" ;;
    I-app-fullscreen) echo "&cases=fullscreen" ;;
  esac
}

launch() {
  local device=$1 route=$2 url=$3
  if [[ $route == safari ]]; then
    xcrun simctl terminate "$device" com.apple.mobilesafari 2>/dev/null || true
    for _ in 1 2 3; do xcrun simctl openurl "$device" "$url" && break; sleep 10; done || true
  else
    rm -f "$(xcrun simctl get_app_container "$device" "$BUNDLE" data)/Documents/result.json"
    for _ in 1 2 3; do
      xcrun simctl launch --terminate-running-process "$device" "$BUNDLE" --url "$url" \
        --fullscreen "$([[ $route == I-app-fullscreen ]] && echo 1 || echo 0)" >/dev/null && break
      sleep 10
    done || true
  fi
}

# A row the page could not post reaches out/native.jsonl through the app's own report, when it wrote one.
wait_row() {
  local device=$1 route=$2 token=$3 phase=$4 native
  for _ in $(seq 240); do
    if python3 -I "$HERE/has_row.py" "$OUT/rows.jsonl" "$token" "$phase"; then echo row; return; fi
    if [[ $route != safari ]]; then
      native="$(xcrun simctl get_app_container "$device" "$BUNDLE" data)/Documents/result.json"
      if [[ -s $native ]] && grep -q "$token" "$native"; then
        sleep 5
        python3 -I "$HERE/has_row.py" "$OUT/rows.jsonl" "$token" "$phase" && { echo row; return; }
        (cat "$native"; echo) >>"$OUT/native.jsonl"; echo native; return
      fi
    fi
    sleep 1
  done
  xcrun simctl io "$device" screenshot "$OUT/$token-$phase-timeout.png" >/dev/null 2>&1 || true
  echo timeout
}

run_route() {
  local device=$1 runtime=$2 route=$3 round=$4 token="$3-$2-$4" base
  base="$(url_of "$route")?route=$route/$runtime&round=$round&token=$token&report=$NET&wt=https://probe-host.test:8444/wt&hash=$hash$(cases_of "$route")"
  launch "$device" "$route" "$base&phase=write"
  echo "$route/$runtime round $round write: $(wait_row "$device" "$route" "$token" write)"
  [[ $route == iso-* || $route == I-app-fullscreen ]] && return
  sleep "${SETTLE_S:-30}"
  [[ $route == safari ]] || xcrun simctl terminate "$device" "$BUNDLE" || true
  launch "$device" "$route" "$base&phase=read"
  echo "$route/$runtime round $round read: $(wait_row "$device" "$route" "$token" read)"
}

ROUTES=(I-app I-app-fullscreen I-net safari iso-probe iso-tauri iso-capacitor iso-https)
for round in $(seq "$ROUNDS"); do
  order=$(python3 -I -c 'import random, sys; c = sys.argv[2:]; random.Random(int(sys.argv[1])).shuffle(c); print(*c)' \
    $((SEED + round)) "${ROUTES[@]}")
  for k in "${!RUNTIMES[@]}"; do
    for route in $order; do run_route "${DEVICES[$k]}" "${RUNTIMES[$k]}" "$route" "$round"; done
  done
done
