#!/usr/bin/env bash
# The Swift app for the iOS simulator without an Xcode project: swiftc links the SwiftUI screen, the core's C header
# and the two static libraries into OUT/SwiftApp.app.
#   lab/swift-app/build.sh CORE.a DECODE.a OUT    the core (swift-app-core) built for aarch64-apple-ios-sim
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
absolute() { echo "$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; }
CORE="$(absolute "$1")" DECODE="$(absolute "$2")" OUT="$(mkdir -p "$3" && cd "$3" && pwd)"
SDK="$(xcrun --sdk iphonesimulator --show-sdk-path)"
MINOS=15.1
APP="$OUT/SwiftApp.app"
mkdir -p "$APP"
swiftc -sdk "$SDK" -target "arm64-apple-ios$MINOS-simulator" -O -parse-as-library -module-name SwiftApp \
  -import-objc-header "$HERE/core/wtpacs.h" "$HERE"/app/*.swift -o "$APP/SwiftApp" \
  "$CORE" "$DECODE" -lc++ -lobjc -framework UIKit -framework SwiftUI -framework Foundation -framework QuartzCore \
  -framework Metal -framework CoreGraphics -framework CoreFoundation -framework Security -framework SystemConfiguration
# The SDK the binary records picks its screen: docs/native/evidence/compose-app.md §The iOS screen's cause.
vtool -set-build-version 7 "$MINOS" "$(xcrun --sdk iphonesimulator --show-sdk-version)" -replace \
  -output "$APP/SwiftApp.sdk" "$APP/SwiftApp" && mv "$APP/SwiftApp.sdk" "$APP/SwiftApp"
cp "$HERE/app/Info.plist" "$APP/"
codesign --force --sign - "$APP"
echo "$APP"
