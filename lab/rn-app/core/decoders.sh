#!/usr/bin/env bash
# The check's decoders (ingest/coded-frames/decode.cpp over OpenJPH and dav1d at ingest/tools.sh's pins) cross-built
# for the app, into OUT/payload, where client/native's build.rs looks (INGEST_BUILD=OUT): libdecode.so for Android,
# libdecode.a for iOS (beside an empty libdecode.so, which build.rs only checks for; Xcode links the .a).
#   decoders.sh android OUT      NDK= the NDK's root; x86_64, API 24
#   decoders.sh ios-sim OUT      Xcode's iphonesimulator SDK; arm64
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
KIND=$1 OUT="$(mkdir -p "$2" && cd "$2" && pwd)"
eval "$(grep -E '^(DAV1D_TAG|DAV1D_COMMIT|OJPH_TAG|OJPH_COMMIT)=' "$ROOT/ingest/tools.sh")"
SRC="$OUT/src" PREFIX="$OUT/prefix"
mkdir -p "$SRC" "$PREFIX" "$OUT/payload"

clone_pinned() {
  local url=$1 tag=$2 commit=$3 dir=$4
  [[ -d "$dir" ]] || git -c advice.detachedHead=false clone -q --depth 1 --branch "$tag" "$url" "$dir"
  [[ "$(git -C "$dir" rev-parse HEAD)" == "$commit" ]] || { echo "$url $tag is not $commit" >&2; exit 1; }
}
clone_pinned https://github.com/videolan/dav1d.git "$DAV1D_TAG" "$DAV1D_COMMIT" "$SRC/dav1d"
clone_pinned https://github.com/aous72/OpenJPH.git "$OJPH_TAG" "$OJPH_COMMIT" "$SRC/openjph"

case $KIND in
  android)
    BIN="$NDK/toolchains/llvm/prebuilt/linux-x86_64/bin"
    CC="$BIN/x86_64-linux-android24-clang" CXX="$BIN/x86_64-linux-android24-clang++"
    CMAKE_TARGET=(-DCMAKE_TOOLCHAIN_FILE="$NDK/build/cmake/android.toolchain.cmake" -DANDROID_ABI=x86_64 -DANDROID_PLATFORM=24)
    cat >"$OUT/cross.txt" <<CROSS
[binaries]
c = '$CC'
ar = '$BIN/llvm-ar'
strip = '$BIN/llvm-strip'
[host_machine]
system = 'android'
cpu_family = 'x86_64'
cpu = 'x86_64'
endian = 'little'
CROSS
    ;;
  ios-sim)
    SDK="$(xcrun --sdk iphonesimulator --show-sdk-path)"
    FLAGS="-arch arm64 -mios-simulator-version-min=15.1 -isysroot $SDK"
    CC="$(xcrun --sdk iphonesimulator -f clang)" CXX="$(xcrun --sdk iphonesimulator -f clang++)"
    CMAKE_TARGET=(-DCMAKE_SYSTEM_NAME=iOS -DCMAKE_OSX_SYSROOT=iphonesimulator -DCMAKE_OSX_ARCHITECTURES=arm64
      -DCMAKE_OSX_DEPLOYMENT_TARGET=15.1)
    cat >"$OUT/cross.txt" <<CROSS
[binaries]
c = '$CC'
ar = '$(xcrun --sdk iphonesimulator -f ar)'
strip = '$(xcrun --sdk iphonesimulator -f strip)'
[built-in options]
c_args = [$(printf "'%s'," $FLAGS)]
c_link_args = [$(printf "'%s'," $FLAGS)]
[host_machine]
system = 'darwin'
cpu_family = 'aarch64'
cpu = 'arm64'
endian = 'little'
CROSS
    ;;
  *) echo "android or ios-sim, not $KIND" >&2; exit 2 ;;
esac

meson setup "$OUT/dav1d-b" "$SRC/dav1d" --cross-file "$OUT/cross.txt" --buildtype=release --prefix="$PREFIX" --libdir=lib \
  -Ddefault_library=static -Denable_asm=false -Denable_tools=false -Denable_tests=false -Denable_examples=false >/dev/null
meson install -C "$OUT/dav1d-b" >/dev/null
cmake -S "$SRC/openjph" -B "$OUT/openjph-b" -G Ninja -DCMAKE_BUILD_TYPE=Release "${CMAKE_TARGET[@]}" \
  -DCMAKE_INSTALL_PREFIX="$PREFIX" -DCMAKE_INSTALL_LIBDIR=lib -DBUILD_SHARED_LIBS=OFF -DCMAKE_POSITION_INDEPENDENT_CODE=ON \
  -DOJPH_ENABLE_TIFF_SUPPORT=OFF -DOJPH_BUILD_EXECUTABLES=OFF >/dev/null
cmake --build "$OUT/openjph-b" >/dev/null
cmake --install "$OUT/openjph-b" >/dev/null

DECODE="$ROOT/ingest/coded-frames/decode.cpp"
case $KIND in
  android)
    "$CXX" -std=c++17 -O2 -shared -fPIC -o "$OUT/payload/libdecode.so" "$DECODE" -I"$PREFIX/include" -L"$PREFIX/lib" \
      -lopenjph -ldav1d -static-libstdc++ -lm
    ;;
  ios-sim)
    # shellcheck disable=SC2086
    "$CXX" -std=c++17 -O2 $FLAGS -c -o "$OUT/decode.o" "$DECODE" -I"$PREFIX/include"
    libtool -static -o "$OUT/payload/libdecode.a" "$OUT/decode.o" "$PREFIX/lib/libopenjph.a" "$PREFIX/lib/libdav1d.a"
    : >"$OUT/payload/libdecode.so"
    ;;
esac
ls -l "$OUT/payload"
