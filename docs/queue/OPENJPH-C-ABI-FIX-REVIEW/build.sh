#!/usr/bin/env bash
# build.sh <htj2k_decoder.cpp> <outdir>: inside.sh's OpenJPH step, emsdk 3.1.74 in the scratchpad
set -euo pipefail
S=${SCRATCH:?the scratch tree: emsdk 3.1.74, ojph-src at 345a8bc, fix/ the branch}
source $S/emsdk/emsdk_env.sh >/dev/null 2>&1
W=$S/ojph-build
if [[ ! -d $W ]]; then
  emcmake cmake -S $S/ojph-src -B $W -DCMAKE_BUILD_TYPE=Release $(sed -n '/^emcmake cmake -S "\$WORK\/openjph-src"/,/>\/dev\/null/p' $S/fix/client/decode/wasm/build/inside.sh | grep -oE -- '-D[A-Z_]+=[^ \\]+' | grep -v CMAKE_BUILD_TYPE | grep -v FLAGS) >/dev/null
  cmake --build $W -j"$(nproc)" --target openjph >/dev/null
fi
mkdir -p "$2"
em++ -O3 -std=c++17 "$1" -I$S/ojph-src/src/core/common -I$S/ojph-src/src/core "$(find $W -name 'libopenjph*.a' | head -1)" \
  -msimd128 -fexceptions -sALLOW_MEMORY_GROWTH=1 -sINITIAL_MEMORY=$((4 * 1024 * 1024)) \
  -sMODULARIZE=1 -sEXPORT_NAME=OpenJPHModule -sENVIRONMENT=web,worker,node -sEXPORTED_RUNTIME_METHODS=HEAPU8 \
  -o "$2/openjph.js"
