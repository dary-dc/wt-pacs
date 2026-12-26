#!/usr/bin/env bash
# The variants' binaries into OUT: today/bench (OpenJPH as lab/compose-app/core/decoders.sh builds it) and simde/bench (the
# same, with OpenJPH's *_wasm.cpp kernels over SIMDe); BREAK=1 builds simde/ with one kernel operation broken.
#   CC=clang CXX=clang++ lab/arm-decode/build.sh OUT     needs cmake, ninja, meson, clang or GCC 12+; README.md
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
eval "$(grep -E '^(DAV1D_TAG|DAV1D_COMMIT|OJPH_TAG|OJPH_COMMIT)=' "$ROOT/ingest/tools.sh")"
SIMDE_TAG=v0.8.4 SIMDE_COMMIT=2a00b791016f71a2f49e2a51553e53987ad28a58
SRC="$OUT/src" PREFIX="$OUT/prefix"
mkdir -p "$SRC" "$PREFIX"

clone_pinned() {
  local url=$1 tag=$2 commit=$3 dir=$4
  [[ -d "$dir" ]] || git -c advice.detachedHead=false clone -q --depth 1 --branch "$tag" "$url" "$dir"
  [[ "$(git -C "$dir" rev-parse HEAD)" == "$commit" ]] || { echo "$url $tag is not $commit" >&2; exit 1; }
}
clone_pinned https://github.com/videolan/dav1d.git "$DAV1D_TAG" "$DAV1D_COMMIT" "$SRC/dav1d"
clone_pinned https://github.com/aous72/OpenJPH.git "$OJPH_TAG" "$OJPH_COMMIT" "$SRC/openjph"
clone_pinned https://github.com/simd-everywhere/simde.git "$SIMDE_TAG" "$SIMDE_COMMIT" "$SRC/simde"

[[ -f "$PREFIX/lib/libdav1d.a" ]] || {
  meson setup "$OUT/dav1d-b" "$SRC/dav1d" --buildtype=release --prefix="$PREFIX" --libdir=lib \
    -Ddefault_library=static -Denable_asm=false -Denable_tools=false -Denable_tests=false -Denable_examples=false >/dev/null
  meson install -C "$OUT/dav1d-b" >/dev/null
}

openjph() {
  local variant=$1 flags=$2
  cmake -S "$SRC/openjph" -B "$OUT/$variant/openjph-b" -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS="$flags" \
    -DCMAKE_INSTALL_PREFIX="$OUT/$variant/openjph" -DCMAKE_INSTALL_LIBDIR=lib -DBUILD_SHARED_LIBS=OFF \
    -DCMAKE_POSITION_INDEPENDENT_CODE=ON -DOJPH_ENABLE_TIFF_SUPPORT=OFF -DOJPH_BUILD_EXECUTABLES=OFF >/dev/null
  cmake --build "$OUT/$variant/openjph-b" >/dev/null
  cmake --install "$OUT/$variant/openjph-b" >/dev/null
}

bench() {
  local variant=$1; shift
  "${CXX:-c++}" -std=c++17 -O2 -o "$OUT/$variant/bench" "$HERE/bench.cpp" "$ROOT/ingest/coded-frames/decode.cpp" "$@" \
    -I"$OUT/$variant/openjph/include" -I"$PREFIX/include" -L"$OUT/$variant/openjph/lib" -L"$PREFIX/lib" -lopenjph -ldav1d -lpthread
}

openjph today ""
bench today

# OpenJPH's dispatch takes its *_wasm.cpp kernels when these two are defined; OJPH_EMSCRIPTEN also sets byte_alignment 64 -> 16.
SIMD="-DOJPH_ENABLE_WASM_SIMD -DOJPH_EMSCRIPTEN -I$HERE/simde-shim -I$SRC/simde${BREAK:+ -DARM_DECODE_BREAK_KERNEL}"
openjph simde "$SIMD"
core="$SRC/openjph/src/core"
kernels=()
for k in "$core"/codestream/*_wasm.cpp "$core"/coding/*_wasm.cpp "$core"/transform/*_wasm.cpp; do
  o="$OUT/simde/$(basename "$k" .cpp).o"
  # shellcheck disable=SC2086
  "${CXX:-c++}" -std=c++14 -O3 -DNDEBUG -fPIC $SIMD -I"$core/openjph" -I"$core/common" -I"$core/codestream" -I"$core/coding" \
    -I"$core/transform" -I"$core/others" -c -o "$o" "$k"
  kernels+=("$o")
done
bench simde "${kernels[@]}"
ls -l "$OUT"/today/bench "$OUT"/simde/bench
