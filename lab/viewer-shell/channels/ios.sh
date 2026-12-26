#!/usr/bin/env bash
# The channels visit on each simulator runtime: docs/app/evidence/port-to-worker.md. Writes OUT/<SYSTEM>-<runtime>.json.
#   lab/viewer-shell/channels/ios.sh RUNTIME...   macOS with Xcode; SYSTEM=ios-lean for leanest-link-on-the-iphone.md's arms
set -euo pipefail
SYSTEM="${SYSTEM:-ios}"
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
BUNDLE=net.wtpacs.viewershell
DEVICES=()
trap 'for d in "${DEVICES[@]:-}"; do [[ -n $d ]] && xcrun simctl delete "$d" || true; done' EXIT

app="$OUT/build/Shell.app"
rm -rf "$app" && mkdir -p "$app/site/channels"
python3 -I - "$app/Info.plist" "$BUNDLE" <<'PY'
import plistlib, sys
path, bundle = sys.argv[1:]
plistlib.dump({"CFBundleIdentifier": bundle, "CFBundleExecutable": "Shell", "CFBundleName": "Shell",
               "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.0", "CFBundleVersion": "1",
               "CFBundleSupportedPlatforms": ["iPhoneSimulator"], "MinimumOSVersion": "17.0", "UIDeviceFamily": [1],
               "LSRequiresIPhoneOS": True, "UILaunchScreen": {}}, open(path, "wb"))
PY
xcrun --sdk iphonesimulator swiftc -O -parse-as-library -target "$(uname -m)-apple-ios17.0-simulator" \
  "$HERE/../ios/Shell.swift" "$HERE/../ios/Channels.swift" -o "$app/Shell"
cp "$HERE"/{index.html,page.js,worker.js,frames.js,side.js} "$app/site/channels/"
python3 -I "$HERE/schedule.py" "$SYSTEM" >"$app/site/channels/schedule.json"
codesign --force --sign - "$app"

for runtime in "$@"; do
  d=$(xcrun simctl create "channels-$runtime" "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$runtime")
  DEVICES+=("$d")
  xcrun simctl boot "$d"
  xcrun simctl bootstatus "$d" -b >/dev/null
  xcrun simctl install "$d" "$app"
  xcrun simctl launch "$d" "$BUNDLE" --page /channels/index.html --visit channels >/dev/null
  file="$(xcrun simctl get_app_container "$d" "$BUNDLE" data)/Documents/channels.json"
  for _ in $(seq 1800); do [[ -s $file ]] && break; sleep 1; done
  if [[ -s $file ]]; then cp "$file" "$OUT/$SYSTEM-$runtime.json"; echo "$runtime: $(wc -c <"$file") B"
  else echo "{\"timeout\": \"$runtime\"}" >"$OUT/$SYSTEM-$runtime.json"; echo "$runtime: timed out" >&2; fi
  xcrun simctl shutdown "$d" || true
done
