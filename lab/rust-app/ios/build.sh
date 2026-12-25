#!/usr/bin/env bash
# The simulator's app with no Xcode project: cargo's binary, the Info.plist Slint's iOS guide asks for, an ad-hoc sign.
#   lab/rust-app/ios/build.sh DECODERS OUT    DECODERS as lab/compose-app/core/decoders.sh ios-sim leaves it
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
DECODERS="$(cd "$1" && pwd)" OUT="$(mkdir -p "$2" && cd "$2" && pwd)"
export IPHONEOS_DEPLOYMENT_TARGET=15.0
# build.rs asks for libdecode.so and links -ldecode, which ld finds as the .so first: here the .so is the archive.
mkdir -p "$OUT/decode/payload"
cp "$DECODERS/payload/libdecode.a" "$OUT/decode/payload/libdecode.so"
(cd "$HERE/../.." && INGEST_BUILD="$OUT/decode" RUSTFLAGS="-C link-arg=-lc++" \
  cargo build -q --release -p rust-app --bin rust-app --target aarch64-apple-ios-sim)
APP="$OUT/RustApp.app"
mkdir -p "$APP"
cp "$HERE/../../../target/aarch64-apple-ios-sim/release/rust-app" "$APP/"
cp "$HERE/Info.plist" "$APP/"
codesign --force --sign - "$APP"
echo "$APP"
