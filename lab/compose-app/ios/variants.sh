#!/usr/bin/env bash
# The built app and three copies of it, each changing one thing the system may read to size its screen, in OUT/<name>/:
# base; plist (the Info.plist keys Xcode writes); minos (deployment target 18.0); sdk (the SDK the binary records, the
# installed one). Each one's recorded build version and Info.plist in OUT/variants.txt. docs/native/evidence/compose-app.md
#   lab/compose-app/ios/variants.sh APP OUT
set -euo pipefail
APP=$1 OUT="$(mkdir -p "$2" && cd "$2" && pwd)"
EXE=ComposeAppIos IOS_SIMULATOR=7
SDK_VERSION="$(xcrun --sdk iphonesimulator --show-sdk-version)"
SDK_BUILD="$(xcrun --sdk iphonesimulator --show-sdk-build-version)"
read -r MINOS SDK < <(vtool -show-build "$APP/$EXE" | awk '$1 == "minos" {m = $2} $1 == "sdk" {s = $2} END {print m, s}')
[[ $SDK =~ ^[0-9.]+$ ]] || SDK=0.0

copy() { rm -rf "$OUT/$1" && mkdir -p "$OUT/$1" && cp -R "$APP" "$OUT/$1/" && echo "$OUT/$1/$(basename "$APP")"; }
build_version() { vtool -set-build-version "$IOS_SIMULATOR" "$2" "$3" -replace -output "$1/$EXE.new" "$1/$EXE" && mv "$1/$EXE.new" "$1/$EXE"; }

copy base >/dev/null
plist="$(copy plist)/Info.plist"
plutil -insert CFBundleSupportedPlatforms -json '["iPhoneSimulator"]' "$plist"
plutil -insert DTPlatformName -string iphonesimulator "$plist"
plutil -insert DTPlatformVersion -string "$SDK_VERSION" "$plist"
plutil -insert DTPlatformBuild -string "$SDK_BUILD" "$plist"
plutil -insert DTSDKName -string "iphonesimulator$SDK_VERSION" "$plist"
plutil -insert DTSDKBuild -string "$SDK_BUILD" "$plist"
plutil -insert DTCompiler -string com.apple.compilers.llvm.clang.1_0 "$plist"
plutil -insert DTXcode -string "$(xcodebuild -version | awk 'NR == 1 {split($2, v, "."); printf "%d%d%d0", v[1] / 10, v[1] % 10, v[2]}')" "$plist"
plutil -insert DTXcodeBuild -string "$(xcodebuild -version | awk 'NR == 2 {print $3}')" "$plist"
plutil -insert BuildMachineOSBuild -string "$(sw_vers -buildVersion)" "$plist"
build_version "$(copy minos)" 18.0 "$SDK"
build_version "$(copy sdk)" "$MINOS" "$SDK_VERSION"

: >"$OUT/variants.txt"
for name in base plist minos sdk; do
  app="$OUT/$name/$(basename "$APP")"
  codesign --force --sign - "$app" 2>/dev/null
  { echo "== $name"; vtool -show-build "$app/$EXE" | grep -E 'platform|minos|sdk'; plutil -convert json -o - "$app/Info.plist"; echo; } >>"$OUT/variants.txt"
done
