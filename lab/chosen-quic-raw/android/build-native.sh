#!/usr/bin/env bash
# quiche's C API for the emulator's x86_64 with the environment cargo-ndk 4.1.2 sets (quiche's README builds Android with
# it), bindgen on the NDK's own libclang and target, versioned as NDK 30's headers require; then our JNI linked over it
# into app/src/main/jniLibs/x86_64/libquicvisit.so. docs/app/evidence/chosen-quic-raw.md §What is run
#   lab/chosen-quic-raw/android/build-native.sh QUICHE NDK    QUICHE the extracted crate; rustup on PATH
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
QUICHE="$(cd "$1" && pwd)" NDK=$2
API=24 TARGET=x86_64-linux-android
TC="$NDK/toolchains/llvm/prebuilt/linux-x86_64/bin"
rustup target add "$TARGET" >/dev/null
rustup component add rustfmt >/dev/null  # boring-sys names its ErrLib from bindgen's output as rustfmt lays it out
export ANDROID_NDK_HOME="$NDK" CC_x86_64_linux_android="$TC/clang" CXX_x86_64_linux_android="$TC/clang++" \
  CFLAGS_x86_64_linux_android="--target=$TARGET$API" CXXFLAGS_x86_64_linux_android="--target=$TARGET$API" \
  AR_x86_64_linux_android="$TC/llvm-ar" CARGO_TARGET_X86_64_LINUX_ANDROID_LINKER="$TC/$TARGET$API-clang" \
  BINDGEN_EXTRA_CLANG_ARGS_x86_64_linux_android="--target=$TARGET$API --sysroot=$TC/../sysroot" LIBCLANG_PATH="$TC/../lib"
(cd "$QUICHE" && cargo build -q --release --locked --target "$TARGET" --features ffi)
mkdir -p "$HERE/app/src/main/jniLibs/x86_64"
"$TC/$TARGET$API-clang++" -shared -fPIC -O2 -Wall -static-libstdc++ -I "$QUICHE/include" -x c "$HERE/jni/conn.c" "$HERE/jni/jni.c" \
  -x none "$QUICHE/target/$TARGET/release/libquiche.a" -Wl,--gc-sections -Wl,--exclude-libs,ALL -llog -ldl -lm \
  -o "$HERE/app/src/main/jniLibs/x86_64/libquicvisit.so"
