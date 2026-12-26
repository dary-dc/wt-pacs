#!/usr/bin/env bash
# The visits of docs/app/evidence/worker-port-wait-ios.md on each simulator runtime: per round, each join once in a seeded
# order, the phases in a seeded order; rows to OUT/rows.jsonl.
#   lab/viewer-shell/ios/port-wait.sh RUNTIME...   macOS with Xcode
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
RUNTIMES=("$@")
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-3}"
BUNDLE=net.wtpacs.portwait
: >"$OUT/rows.jsonl"

DEVICES=()
trap 'for d in "${DEVICES[@]:-}"; do [[ -n $d ]] && xcrun simctl delete "$d" || true; done' EXIT

app="$OUT/build/Shell.app"
rm -rf "$app" && mkdir -p "$app/site/lab/viewer-shell"
python3 -I - "$app/Info.plist" "$BUNDLE" <<'PY'
import plistlib, sys
path, bundle = sys.argv[1:]
plistlib.dump({"CFBundleIdentifier": bundle, "CFBundleExecutable": "Shell", "CFBundleName": "Shell",
               "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.0", "CFBundleVersion": "1",
               "CFBundleSupportedPlatforms": ["iPhoneSimulator"], "MinimumOSVersion": "17.0", "UIDeviceFamily": [1],
               "LSRequiresIPhoneOS": True, "UILaunchScreen": {}}, open(path, "wb"))
PY
xcrun --sdk iphonesimulator swiftc -O -parse-as-library -target "$(uname -m)-apple-ios17.0-simulator" \
  "$HERE/Shell.swift" "$HERE/Channels.swift" -o "$app/Shell"
cp -R "$HERE/../port-wait" "$app/site/lab/viewer-shell/"
codesign --force --sign - "$app"

for runtime in "${RUNTIMES[@]}"; do
  d=$(xcrun simctl create "port-wait-$runtime" "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$runtime")
  DEVICES+=("$d")
  xcrun simctl boot "$d"
  xcrun simctl bootstatus "$d" -b >/dev/null
  xcrun simctl install "$d" "$app"
done

# One visit on device $1; prints Documents/check.json once written, or "timeout".
visit() {
  local d=$1 page=$2 path
  path="$(xcrun simctl get_app_container "$d" "$BUNDLE" data)/Documents/check.json"
  rm -f "$path"
  xcrun simctl launch --terminate-running-process "$d" "$BUNDLE" --visit check --page "$page" >/dev/null
  for _ in $(seq 120); do
    if [[ -s $path ]]; then cat "$path"; xcrun simctl terminate "$d" "$BUNDLE" || true; return; fi
    sleep 1
  done
  echo '"timeout"'
  xcrun simctl terminate "$d" "$BUNDLE" || true
}

seeded() { python3 -I -c 'import random, sys; a = sys.argv[2:]; random.Random(int(sys.argv[1])).shuffle(a); print(" ".join(a))' "$@"; }

for round in $(seq "$ROUNDS"); do
  for k in "${!RUNTIMES[@]}"; do
    d=${DEVICES[$k]} r=${RUNTIMES[$k]}
    for join in $(seeded "$((20261226 + round * 10 + k))" port page nested); do
      order=$(seeded "$((20261227 + round * 10 + k))" idle scrolled | tr ' ' ,)
      result=$(visit "$d" "/lab/viewer-shell/port-wait/index.html?join=$join&order=$order")
      printf '{"runtime": "%s", "round": %s, "join": "%s", "order": "%s", "result": %s}\n' "$r" "$round" "$join" "$order" "$result" >>"$OUT/rows.jsonl"
      echo "$r round $round $join $order: $(head -c 120 <<<"$result")"
    done
  done
done
