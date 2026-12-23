#!/usr/bin/env bash
# ingest/tools.sh's dav1d and OpenJPH at their pins and ingest/coded-frames/decode.cpp, built for the arm64 iOS
# simulator into one BUILD/payload/libdecode.a, which client/native/build.rs links for an iOS target.
#   BUILD=... lab/viewer-shell/ios/decode.sh     macOS with Xcode, meson, ninja, cmake
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
BUILD="$(mkdir -p "${BUILD:?}" && cd "$BUILD" && pwd)"
TARGET=arm64-apple-ios17.0-simulator
SDK="$(xcrun --sdk iphonesimulator --show-sdk-path)"
eval "$(grep -E '^(DAV1D|OJPH)_(TAG|COMMIT)=' "$ROOT/ingest/tools.sh")"

clone_pinned() {
  [[ -d $4 ]] || git -c advice.detachedHead=false clone -q --depth 1 --branch "$2" "$1" "$4"
  [[ "$(git -C "$4" rev-parse HEAD)" == "$3" ]] || { echo "$1 $2 is not $3" >&2; exit 1; }
}

clone_pinned https://github.com/videolan/dav1d.git "$DAV1D_TAG" "$DAV1D_COMMIT" "$BUILD/dav1d-src"
cat >"$BUILD/ios-sim.meson" <<EOF
[binaries]
c = ['xcrun', '--sdk', 'iphonesimulator', 'clang', '-target', '$TARGET']
cpp = ['xcrun', '--sdk', 'iphonesimulator', 'clang++', '-target', '$TARGET']
ar = ['xcrun', '--sdk', 'iphonesimulator', 'ar']
strip = ['xcrun', '--sdk', 'iphonesimulator', 'strip']
[built-in options]
c_args = ['-isysroot', '$SDK']
c_link_args = ['-isysroot', '$SDK']
[host_machine]
system = 'darwin'
subsystem = 'ios-simulator'
cpu_family = 'aarch64'
cpu = 'arm64'
endian = 'little'
EOF
meson setup "$BUILD/dav1d-b" "$BUILD/dav1d-src" --cross-file "$BUILD/ios-sim.meson" --buildtype=release \
  --prefix="$BUILD/dav1d" --libdir=lib --default-library=static -Dbitdepths=8,16 -Denable_tests=false -Denable_tools=false >/dev/null
meson install -C "$BUILD/dav1d-b" >/dev/null

clone_pinned https://github.com/aous72/OpenJPH.git "$OJPH_TAG" "$OJPH_COMMIT" "$BUILD/openjph-src"
cmake -S "$BUILD/openjph-src" -B "$BUILD/openjph-b" -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_SYSTEM_NAME=iOS \
  -DCMAKE_OSX_SYSROOT=iphonesimulator -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_DEPLOYMENT_TARGET=17.0 \
  -DCMAKE_TRY_COMPILE_TARGET_TYPE=STATIC_LIBRARY -DBUILD_SHARED_LIBS=OFF -DOJPH_BUILD_EXECUTABLES=OFF \
  -DOJPH_ENABLE_TIFF_SUPPORT=OFF -DCMAKE_INSTALL_PREFIX="$BUILD/openjph" -DCMAKE_INSTALL_LIBDIR=lib >/dev/null
cmake --build "$BUILD/openjph-b" >/dev/null
cmake --install "$BUILD/openjph-b" >/dev/null

mkdir -p "$BUILD/payload"
xcrun --sdk iphonesimulator clang++ -target "$TARGET" -std=c++17 -O2 -c "$ROOT/ingest/coded-frames/decode.cpp" \
  -I"$BUILD/dav1d/include" -I"$BUILD/openjph/include" -o "$BUILD/payload/decode.o"
xcrun libtool -static -o "$BUILD/payload/libdecode.a" "$BUILD/payload/decode.o" "$BUILD/dav1d/lib/libdav1d.a" "$BUILD"/openjph/lib/libopenjph*.a
ls -l "$BUILD/payload/libdecode.a"
