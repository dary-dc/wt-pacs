#!/usr/bin/env bash
# The iOS simulator app without an Xcode project: UniFFI's Swift module, the Compose framework and the Swift side
# linked by swiftc into OUT/ComposeApp.app.
#   lab/compose-app/ios/build.sh CORE.a DECODE.a OUT    the core built for aarch64-apple-ios-sim; GRADLE= the gradle command
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
LAB="$(cd "$HERE/../.." && pwd)"
absolute() { echo "$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; }
CORE="$(absolute "$1")" DECODE="$(absolute "$2")" OUT="$(mkdir -p "$3" && cd "$3" && pwd)"
SDK="$(xcrun --sdk iphonesimulator --show-sdk-path)"
MINOS=15.1
TARGET=arm64-apple-ios$MINOS-simulator
GEN="$OUT/uniffi"

(cd "$LAB" && cargo run -q -p compose-app-bindgen -- generate --library "$CORE" --language swift --no-format --out-dir "$GEN")
(cd "$HERE/.." && $GRADLE :app:linkReleaseFrameworkIosSimulatorArm64)
FRAMEWORKS="$HERE/../app/build/bin/iosSimulatorArm64/releaseFramework"

swiftc -sdk "$SDK" -target "$TARGET" -O -parse-as-library -module-name compose_app_core -emit-module \
  -emit-module-path "$OUT/compose_app_core.swiftmodule" -emit-object -o "$OUT/compose_app_core.o" \
  -Xcc -fmodule-map-file="$GEN/compose_app_coreFFI.modulemap" -I "$GEN" "$GEN/compose_app_core.swift"
APP="$OUT/ComposeApp.app"
mkdir -p "$APP"
swiftc -sdk "$SDK" -target "$TARGET" -O -parse-as-library -module-name ComposeAppIos -I "$OUT" -F "$FRAMEWORKS" \
  -Xcc -fmodule-map-file="$GEN/compose_app_coreFFI.modulemap" -I "$GEN" \
  "$HERE/app/App.swift" "$OUT/compose_app_core.o" -o "$APP/ComposeAppIos" \
  -framework ComposeApp "$CORE" "$DECODE" -lc++ -lsqlite3 -lobjc \
  -framework UIKit -framework Foundation -framework QuartzCore -framework Metal -framework CoreGraphics -framework CoreText \
  -framework CoreFoundation -framework Security -framework SystemConfiguration
# The SDK the binary records (platform 7, the iOS simulator) picks its screen: swiftc's link records 15.5, which the system runs at 390 x 844 points.
vtool -set-build-version 7 "$MINOS" "$(xcrun --sdk iphonesimulator --show-sdk-version)" -replace \
  -output "$APP/ComposeAppIos.sdk" "$APP/ComposeAppIos" && mv "$APP/ComposeAppIos.sdk" "$APP/ComposeAppIos"
cp "$HERE/app/Info.plist" "$APP/"
codesign --force --sign - "$APP"
echo "$APP"
