#!/usr/bin/env bash
# The Swift app for the iOS simulator without an Xcode project: swiftc compiles it against the system's Network framework
# alone into OUT/ChosenQuicRaw.app.
#   lab/chosen-quic-raw/ios/build.sh OUT
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
SDK="$(xcrun --sdk iphonesimulator --show-sdk-path)"
APP="$OUT/ChosenQuicRaw.app"
mkdir -p "$APP"
swiftc -sdk "$SDK" -target arm64-apple-ios16.0-simulator -O -parse-as-library -module-name ChosenQuicRaw \
  "$HERE"/*.swift -o "$APP/ChosenQuicRaw" -framework UIKit -framework SwiftUI -framework Foundation -framework Network \
  -framework Security
cp "$HERE/Info.plist" "$APP/"
codesign --force --sign - "$APP"
echo "$APP"
