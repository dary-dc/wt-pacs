#!/usr/bin/env bash
# ingest/tools.sh's dav1d and OpenJPH at their pins and ingest/coded-frames/decode.cpp, built for one Android ABI
# (ABI=x86_64, the emulator, by default; arm64-v8a, a phone) into one BUILD/payload/libdecode.a, which
# client/native/build.rs links for an Android target.
#   BUILD=... NDK=... [ABI=...] lab/viewer-shell/android/decode.sh     Linux with meson, ninja, cmake, nasm
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
BUILD="$(mkdir -p "${BUILD:?}" && cd "$BUILD" && pwd)"
API=26
ABI="${ABI:-x86_64}"
case "$ABI" in
  x86_64) CPU=x86_64 ;;
  arm64-v8a) CPU=aarch64 ;;
  *) echo "ABI $ABI: x86_64 or arm64-v8a" >&2; exit 1 ;;
esac
BIN="${NDK:?}/toolchains/llvm/prebuilt/linux-x86_64/bin"
eval "$(grep -E '^(DAV1D|OJPH)_(TAG|COMMIT)=' "$ROOT/ingest/tools.sh")"

clone_pinned() {
  [[ -d $4 ]] || git -c advice.detachedHead=false clone -q --depth 1 --branch "$2" "$1" "$4"
  [[ "$(git -C "$4" rev-parse HEAD)" == "$3" ]] || { echo "$1 $2 is not $3" >&2; exit 1; }
}

clone_pinned https://github.com/videolan/dav1d.git "$DAV1D_TAG" "$DAV1D_COMMIT" "$BUILD/dav1d-src"
cat >"$BUILD/android.meson" <<MESON
[binaries]
c = '$BIN/$CPU-linux-android$API-clang'
cpp = '$BIN/$CPU-linux-android$API-clang++'
ar = '$BIN/llvm-ar'
strip = '$BIN/llvm-strip'
[host_machine]
system = 'android'
cpu_family = '$CPU'
cpu = '$CPU'
endian = 'little'
MESON
meson setup "$BUILD/dav1d-b" "$BUILD/dav1d-src" --cross-file "$BUILD/android.meson" --buildtype=release \
  --prefix="$BUILD/dav1d" --libdir=lib --default-library=static -Dbitdepths=8,16 -Denable_tests=false -Denable_tools=false >/dev/null
meson install -C "$BUILD/dav1d-b" >/dev/null

clone_pinned https://github.com/aous72/OpenJPH.git "$OJPH_TAG" "$OJPH_COMMIT" "$BUILD/openjph-src"
cmake -S "$BUILD/openjph-src" -B "$BUILD/openjph-b" -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_TOOLCHAIN_FILE="$NDK/build/cmake/android.toolchain.cmake" -DANDROID_ABI=$ABI -DANDROID_PLATFORM=$API \
  -DBUILD_SHARED_LIBS=OFF -DOJPH_BUILD_EXECUTABLES=OFF -DOJPH_ENABLE_TIFF_SUPPORT=OFF \
  -DCMAKE_INSTALL_PREFIX="$BUILD/openjph" -DCMAKE_INSTALL_LIBDIR=lib >/dev/null
cmake --build "$BUILD/openjph-b" >/dev/null
cmake --install "$BUILD/openjph-b" >/dev/null

mkdir -p "$BUILD/payload"
"$BIN/$CPU-linux-android$API-clang++" -std=c++17 -O2 -fPIC -c "$ROOT/ingest/coded-frames/decode.cpp" \
  -I"$BUILD/dav1d/include" -I"$BUILD/openjph/include" -o "$BUILD/payload/decode.o"
rm -f "$BUILD/payload/libdecode.a"
{ echo "create $BUILD/payload/libdecode.a"; echo "addmod $BUILD/payload/decode.o"
  for a in "$BUILD/dav1d/lib/libdav1d.a" "$BUILD"/openjph/lib/libopenjph*.a; do echo "addlib $a"; done; echo save; echo end; } | "$BIN/llvm-ar" -M
ls -l "$BUILD/payload/libdecode.a"
