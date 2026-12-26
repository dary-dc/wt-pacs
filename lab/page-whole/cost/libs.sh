#!/usr/bin/env bash
# lab/loopback-relay as the app's libloopback_relay.so for each ABI, linked for 16 KB pages and checked by readelf.
#   lab/page-whole/cost/libs.sh [ABI...]    NDK= the NDK's root; ABIs arm64-v8a (the phone's) and x86_64 (the emulator's)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
BIN="$NDK/toolchains/llvm/prebuilt/linux-x86_64/bin"
for abi in "${@:-arm64-v8a x86_64}"; do
  for a in $abi; do
    case $a in
      arm64-v8a) triple=aarch64-linux-android ;;
      x86_64) triple=x86_64-linux-android ;;
      *) echo "no such ABI: $a" >&2; exit 1 ;;
    esac
    env=${triple//-/_}
    rustup target add "$triple" > /dev/null
    (cd "$ROOT/lab" && env "CC_$env=$BIN/${triple}26-clang" "AR_$env=$BIN/llvm-ar" \
      "CARGO_TARGET_${env^^}_LINKER=$BIN/${triple}26-clang" \
      cargo rustc -q --release -p loopback-relay --lib --target "$triple" --crate-type cdylib -- -C link-arg=-Wl,-z,max-page-size=16384)
    so="${CARGO_TARGET_DIR:-$ROOT/target}/$triple/release/libloopback_relay.so"
    # Every LOAD segment aligned to at least 16 KB (2**14), as Android 15's 16 KB devices require.
    aligns=$("$BIN/llvm-readelf" -lW "$so" | awk '$1 == "LOAD" {print $NF}' | sort -u | tr '\n' ' ')
    for x in $aligns; do (( x >= 0x4000 )) || { echo "$a: a LOAD segment aligned to $x" >&2; exit 1; }; done
    mkdir -p "$ROOT/lab/page-whole/android/app/jniLibs/$a"
    cp "$so" "$ROOT/lab/page-whole/android/app/jniLibs/$a/"
    echo "$a $(stat -c %s "$so") bytes, LOAD aligned $aligns"
  done
done
