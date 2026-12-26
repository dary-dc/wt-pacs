#!/usr/bin/env bash
# quiche's C API for the emulator's x86_64, built as quiche's README builds it for Android, and our JNI linked over it
# into app/src/main/jniLibs/x86_64/libquicvisit.so.
#   lab/chosen-quic-raw/android/build-native.sh QUICHE NDK    QUICHE the extracted crate; rustup on PATH
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
QUICHE="$(cd "$1" && pwd)" NDK=$2
API=24 TARGET=x86_64-linux-android
TC="$NDK/toolchains/llvm/prebuilt/linux-x86_64/bin"
rustup target add "$TARGET" >/dev/null
export ANDROID_NDK_HOME="$NDK" CC_x86_64_linux_android="$TC/$TARGET$API-clang" CXX_x86_64_linux_android="$TC/$TARGET$API-clang++" \
  AR_x86_64_linux_android="$TC/llvm-ar" CARGO_TARGET_X86_64_LINUX_ANDROID_LINKER="$TC/$TARGET$API-clang"
(cd "$QUICHE" && cargo build -q --release --locked --target "$TARGET" --features ffi)
mkdir -p "$HERE/app/src/main/jniLibs/x86_64"
"$TC/$TARGET$API-clang++" -shared -fPIC -O2 -Wall -static-libstdc++ -I "$QUICHE/include" -x c "$HERE/jni/conn.c" "$HERE/jni/jni.c" \
  -x none "$QUICHE/target/$TARGET/release/libquiche.a" -Wl,--gc-sections -Wl,--exclude-libs,ALL -llog -ldl -lm \
  -o "$HERE/app/src/main/jniLibs/x86_64/libquicvisit.so"
