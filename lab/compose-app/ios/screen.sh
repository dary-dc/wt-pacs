#!/usr/bin/env bash
# Each app launched once on a new iPhone 16 to record the screen its process is given (no visit, no Compose), and the
# screenshot, in OUT/screen-<name>/; prints the first name whose bounds are the device's 393 x 852 points, or nothing.
#   lab/compose-app/ios/screen.sh RUNTIME NAME=APP...
set -euo pipefail
RUNTIME=$1
shift
OUT="$(mkdir -p "${OUT:-out}" && cd "${OUT:-out}" && pwd)"
BUNDLE=net.wtpacs.composeapp
DEVICE=$(xcrun simctl create compose-app-screen "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$RUNTIME")
trap 'xcrun simctl delete "$DEVICE" || true' EXIT
xcrun simctl boot "$DEVICE"
xcrun simctl bootstatus "$DEVICE" -b >/dev/null

fits=
for pair in "$@"; do
  name=${pair%%=*} app=${pair#*=} dir="$OUT/screen-${pair%%=*}"
  mkdir -p "$dir"
  xcrun simctl install "$DEVICE" "$app"
  docs="$(xcrun simctl get_app_container "$DEVICE" "$BUNDLE" data)/Documents"
  xcrun simctl launch "$DEVICE" "$BUNDLE" -visit screen >/dev/null
  for _ in $(seq 60); do [[ -e "$docs/done-screen.json" ]] && break; sleep 1; done
  sleep 2
  xcrun simctl io "$DEVICE" screenshot "$dir/screen.png" >/dev/null 2>&1 || true
  cp "$docs/screen.json" "$dir/" 2>/dev/null || echo "no screen.json within 60 s" >"$dir/timeout.txt"
  xcrun simctl terminate "$DEVICE" "$BUNDLE" || true
  xcrun simctl uninstall "$DEVICE" "$BUNDLE"
  echo "$name: $(cat "$dir/screen.json" 2>/dev/null || echo none)" >&2
  [[ -n $fits ]] || ! grep -q '"bounds":\[393.0,852.0\]' "$dir/screen.json" 2>/dev/null || fits=$name
done
echo "$fits"
