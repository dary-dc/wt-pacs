#!/usr/bin/env bash
# The plain visits of docs/native/evidence/react-native-app.md on one simulator, each visit's files in OUT/<round>-plain/.
#   lab/rn-app/ios/run.sh SERIES.sbnd METADATA.json RUNTIME    macOS with Xcode and CocoaPods; series-server built; the
#   Rust module and its decoders in ios/core/lib/; npm ci done in lab/rn-app; OPENSSL= an OpenSSL 3
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2 RUNTIME=$3
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-2}"
BUNDLE=net.wtpacs.rnapp
DEVICE=

source "$HERE/../serve.sh"
trap 'kill "$SERVED" 2>/dev/null || true; [[ -z $DEVICE ]] || xcrun simctl delete "$DEVICE" || true' EXIT
serve "$SBND" "$METADATA" "$OUT/host" 127.0.0.1

(cd "$HERE" && pod install >"$OUT/pod-install.log")
xcodebuild -workspace "$HERE/RnApp.xcworkspace" -scheme RnApp -configuration Release -sdk iphonesimulator -arch arm64 \
  -derivedDataPath "$HERE/build" CODE_SIGNING_ALLOWED=NO build >"$OUT/xcodebuild.log" 2>&1 || { tail -60 "$OUT/xcodebuild.log"; exit 1; }
APP="$HERE/build/Build/Products/Release-iphonesimulator/RnApp.app"

DEVICE=$(xcrun simctl create rn-app "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$RUNTIME")
xcrun simctl boot "$DEVICE"
xcrun simctl bootstatus "$DEVICE" -b >/dev/null

visit() {
  local round=$1 kind=$2 dir="$OUT/$1-$2" docs
  mkdir -p "$dir"
  xcrun simctl uninstall "$DEVICE" "$BUNDLE" || true
  xcrun simctl install "$DEVICE" "$APP"
  xcrun simctl launch "$DEVICE" "$BUNDLE" -visit "$kind" >/dev/null
  docs="$(xcrun simctl get_app_container "$DEVICE" "$BUNDLE" data)/Documents"
  for _ in $(seq 900); do [[ -e "$docs/done-$kind.json" ]] && break; sleep 1; done
  [[ -e "$docs/done-$kind.json" ]] || echo "no done-$kind.json within 900 s" >"$dir/timeout.txt"
  xcrun simctl io "$DEVICE" screenshot "$dir/screen.png" >/dev/null 2>&1 || true
  for f in "$kind.json" first.rgba first.samples jump.rgba jump.samples scroll.rgba scroll.samples; do
    [[ -e "$docs/$f" ]] && cp "$docs/$f" "$dir/"
  done
  xcrun simctl terminate "$DEVICE" "$BUNDLE" || true
  echo "round $round $kind: $(head -c 300 "$dir/$kind.json" 2>/dev/null || echo none)"
}

for round in $(seq "$ROUNDS"); do
  visit "$round" plain
done
