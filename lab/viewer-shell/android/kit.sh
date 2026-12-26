#!/usr/bin/env bash
# The phone's kit of docs/native/evidence/paint-under-page.md §The phone: one APK for arm64-v8a and x86_64, both arms in
# it, the series in its assets, phone.py that runs it, and SHA256SUMS of both.
#   lab/viewer-shell/android/kit.sh SERIES.sbnd METADATA.json KIT   GRADLE= the gradle command; NDK= the Android NDK;
#   BUILD_ARM64= and BUILD_X86_64= decode.sh's builds for each ABI
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2
KIT="$(mkdir -p "$3" && cd "$3" && pwd)"
WORK="$KIT/work"
BIN="${NDK:?}/toolchains/llvm/prebuilt/linux-x86_64/bin"
mkdir -p "$WORK/jni"

source "$HERE/../serve.sh"
site "$METADATA" "$WORK"
mkdir -p "$SITE/lab/viewer-shell"
cp -R "$ROOT/lab/viewer-shell/under" "$SITE/lab/viewer-shell/"
cp "$SBND" "$SITE/series/series.sbnd"

# The painter for one ABI: $1 the ABI, $2 Rust's target, $3 its clang's prefix, $4 decode.sh's build.
painter() {
  local abi=$1 target=$2 clang="$BIN/$3-linux-android26-clang" up
  up=$(tr 'a-z-' 'A-Z_' <<<"$target")
  rustup target add "$target" >/dev/null
  (cd "$ROOT/lab" && env INGEST_BUILD="$4" "CARGO_TARGET_${up}_LINKER=$clang" "CC_${target//-/_}=$clang" \
    "AR_${target//-/_}=$BIN/llvm-ar" cargo rustc -q --release --target "$target" -p app-painter --crate-type cdylib)
  mkdir -p "$WORK/jni/$abi"
  cp "$ROOT/target/$target/release/libapp_painter.so" "$WORK/jni/$abi/"
}
painter arm64-v8a aarch64-linux-android aarch64 "${BUILD_ARM64:?}"
painter x86_64 x86_64-linux-android x86_64 "${BUILD_X86_64:?}"

(cd "$HERE" && SITE="$SITE" JNI="$WORK/jni" $GRADLE assembleDebug)
cp "$HERE/app/build/outputs/apk/debug/app-debug.apk" "$KIT/viewer-shell.apk"
cp "$HERE/phone.py" "$KIT/phone.py"
(cd "$KIT" && sha256sum viewer-shell.apk phone.py >SHA256SUMS)
{ echo "commit $(git -C "$ROOT" rev-parse HEAD)"; rustc --version; echo "NDK $(grep Pkg.Revision "$NDK/source.properties")"
  echo "series $(sha256sum "$SBND" | cut -d' ' -f1) $(basename "$SBND")"; unzip -l "$KIT/viewer-shell.apk" | grep -E 'lib/|series/'; } >"$KIT/build.txt"
rm -rf "$WORK"
cat "$KIT/SHA256SUMS" "$KIT/build.txt"
