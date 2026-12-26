#!/usr/bin/env bash
# quiche's C API for the emulator's x86_64, built as quiche's README builds it for Android (cargo-ndk), and our JNI linked
# over it into app/src/main/jniLibs/x86_64/libquicvisit.so.
#   lab/chosen-quic-raw/android/build-native.sh QUICHE NDK    QUICHE the extracted crate; rustup and cargo-ndk on PATH
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
QUICHE="$(cd "$1" && pwd)" NDK=$2
API=24 TARGET=x86_64-linux-android
TC="$NDK/toolchains/llvm/prebuilt/linux-x86_64/bin"
rustup target add "$TARGET" >/dev/null
(cd "$QUICHE" && ANDROID_NDK_HOME="$NDK" cargo ndk -t x86_64 --platform "$API" build -q --release --locked --features ffi)
mkdir -p "$HERE/app/src/main/jniLibs/x86_64"
"$TC/$TARGET$API-clang++" -shared -fPIC -O2 -Wall -static-libstdc++ -I "$QUICHE/include" -x c "$HERE/jni/conn.c" "$HERE/jni/jni.c" \
  -x none "$QUICHE/target/$TARGET/release/libquiche.a" -Wl,--gc-sections -Wl,--exclude-libs,ALL -llog -ldl -lm \
  -o "$HERE/app/src/main/jniLibs/x86_64/libquicvisit.so"
