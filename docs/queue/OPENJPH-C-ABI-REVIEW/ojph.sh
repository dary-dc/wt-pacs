#!/usr/bin/env bash
# ojph.sh <root> <out>: inside.sh's OpenJPH step, outside a container
set -euo pipefail
ROOT=$1 OUT=$2 B=/tmp/rvbuild CACHE=/tmp/rvbuild/cache
EM=/opt/emsdk
cat >"$EM/config" <<CFG
LLVM_ROOT = '$EM/install/bin'
BINARYEN_ROOT = '$EM/install'
NODE_JS = '$EM/node-v18.20.3-linux-x64/bin/node'
CFG
export EM_CONFIG="$EM/config" EM_CACHE=/opt/emcache PATH="$EM/install/emscripten:$B/venv/bin:$PATH"
WORK="$OUT/.work"
MAP="-ffile-prefix-map=$WORK=/build -ffile-prefix-map=$ROOT=/wt-pacs -ffile-prefix-map=$CACHE=/src"
mkdir -p "$OUT/openjph"
if [[ ! -d "$WORK/openjph" ]]; then
  rm -rf "$WORK"; mkdir -p "$WORK"; cp -r "$CACHE/openjph" "$WORK/openjph-src"
  emcmake cmake -S "$WORK/openjph-src" -B "$WORK/openjph" -DCMAKE_BUILD_TYPE=Release \
    $(sed -n '/^emcmake cmake -S "\$WORK\/openjph-src"/,/>\/dev\/null/p' $ROOT/client/decode/wasm/build/inside.sh | grep -oE -- '-D[A-Z_]+=[^ \\]+' | grep -v CMAKE_BUILD_TYPE | grep -v FLAGS) \
    -DCMAKE_CXX_FLAGS="$MAP" -DCMAKE_C_FLAGS="$MAP" >/dev/null
  cmake --build "$WORK/openjph" -j"$(nproc)" --target openjph >/dev/null
fi
em++ -O3 -std=c++17 "$ROOT/client/decode/wasm/openjph/htj2k_decoder.cpp" \
  -I"$WORK/openjph-src/src/core/common" -I"$WORK/openjph-src/src/core" \
  "$(find "$WORK/openjph" -name 'libopenjph*.a' | head -1)" \
  -msimd128 -fexceptions $MAP \
  -sALLOW_MEMORY_GROWTH=1 -sINITIAL_MEMORY=$((4 * 1024 * 1024)) \
  -sMODULARIZE=1 -sEXPORT_NAME=OpenJPHModule -sENVIRONMENT=web,worker,node -sEXPORTED_RUNTIME_METHODS=HEAPU8 \
  -o "$OUT/openjph/openjph.js"
