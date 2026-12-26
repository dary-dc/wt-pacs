#!/usr/bin/env bash
# The Swift app for the iOS simulator without an Xcode project: swiftc compiles the app with web-transport-ffi's generated
# Swift and links its prebuilt simulator library into OUT/ChosenQuic.app.
#   lab/chosen-quic-webtransport/ios/build.sh PACKAGE OUT    PACKAGE the extracted web-transport-ffi-<version>-swift
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PACKAGE="$(cd "$1" && pwd)" OUT="$(mkdir -p "$2" && cd "$2" && pwd)"
SDK="$(xcrun --sdk iphonesimulator --show-sdk-path)"
SLICE="$PACKAGE/WebTransportFFI.xcframework/ios-arm64_x86_64-simulator"
APP="$OUT/ChosenQuic.app"
mkdir -p "$APP"
swiftc -sdk "$SDK" -target arm64-apple-ios16.0-simulator -O -parse-as-library -module-name ChosenQuic -I "$SLICE/Headers" \
  "$HERE"/*.swift "$PACKAGE/Sources/WebTransportFFI/Generated.swift" -o "$APP/ChosenQuic" \
  "$SLICE/libweb_transport_ffi-iossim.a" -framework UIKit -framework SwiftUI -framework Foundation -framework Security \
  -framework SystemConfiguration -framework CoreFoundation
cp "$HERE/Info.plist" "$APP/"
codesign --force --sign - "$APP"
echo "$APP"
