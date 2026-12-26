#!/usr/bin/env bash
# react-native-webgpu 0.5.17 includes its own "ArrayBuffer.h" by bare name; on iOS React Native 0.89.1's prebuilt
# headers hold react/bridging/ArrayBuffer.h, which Xcode finds first. Names its own by path; fails if nothing changed.
set -euo pipefail
LIB="$(cd "$(dirname "$0")/.." && pwd)/node_modules/react-native-webgpu/cpp/rnwgpu/api"
for f in GPUBuffer.h GPUQueue.h RNWebGPU.h; do
  grep -q '#include "ArrayBuffer.h"' "$LIB/$f"
  sed -i.orig 's|#include "ArrayBuffer.h"|#include "rnwgpu/ArrayBuffer.h"|' "$LIB/$f"
  rm "$LIB/$f.orig"
done
