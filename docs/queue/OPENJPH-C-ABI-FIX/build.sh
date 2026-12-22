#!/usr/bin/env bash
# build.sh <htj2k_decoder.cpp> <outdir>: the product's OpenJPH step with the scratchpad's emsdk
set -euo pipefail
S=/tmp/claude-0/-home-user-wt-pacs/bfd78b6a-806a-5c43-85fc-2647e45ddada/scratchpad
source $S/emsdk/emsdk_env.sh >/dev/null 2>&1
W=$S/ojph-build
if [[ ! -d $W ]]; then
  emcmake cmake -S $S/ojph-src -B $W -DCMAKE_BUILD_TYPE=Release >/dev/null
  cmake --build $W -j"$(nproc)" --target openjph >/dev/null
fi
mkdir -p "$2"
em++ -O3 -std=c++17 "$1" -I$S/ojph-src/src/core/common -I$S/ojph-src/src/core "$(find $W -name 'libopenjph*.a' | head -1)" \
  -msimd128 -fexceptions -sALLOW_MEMORY_GROWTH=1 -sINITIAL_MEMORY=$((4 * 1024 * 1024)) \
  -sMODULARIZE=1 -sEXPORT_NAME=OpenJPHModule -sENVIRONMENT=web,worker,node -sEXPORTED_RUNTIME_METHODS=HEAPU8 \
  -o "$2/openjph.js"
