#!/usr/bin/env bash
# react-native-webgpu 0.5.17 includes two of its headers by bare name, and on iOS React Native 0.89.1's prebuilt
# headers hold react/bridging/ArrayBuffer.h and Promise.h, which Xcode finds first: each named by its path under cpp/.
set -euo pipefail
CPP="$(cd "$(dirname "$0")/.." && pwd)/node_modules/react-native-webgpu/cpp"
for pair in ArrayBuffer.h:rnwgpu/ArrayBuffer.h Promise.h:jsi/Promise.h; do
  name=${pair%%:*} path=${pair#*:}
  [[ -f "$CPP/$path" ]]
  files=$(grep -rl "#include \"$name\"" "$CPP")
  [[ -n $files ]]
  for f in $files; do sed -i.orig "s|#include \"$name\"|#include \"$path\"|" "$f" && rm "$f.orig"; done
done
