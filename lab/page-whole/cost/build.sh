#!/usr/bin/env bash
# Arms (a) and (b)'s APK for one series, built once: DIR/page-whole.apk, DIR/libs.txt. The server is named at each start.
#   lab/page-whole/cost/build.sh METADATA.json DIR    GRADLE= the gradle command; NDK=; client/transport/ts/dist built
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
METADATA="$(realpath "$1")" DIR="$(mkdir -p "$2" && cd "$2" && pwd)"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

# The page's tree as lab/page-whole/android/run.sh makes it, with no transport file.
mkdir -p "$WORK/site/series" "$WORK/lab"
{ git -C "$ROOT" ls-files client lab/viewer lab/frame-clock | grep -E '\.(js|html|css|wasm|sha256)$' | grep -vE '^client/(contract|native)/|\.test\.'
  echo client/transport/ts/dist/ws-session.js; } | tar -C "$ROOT" -cf - -T - | tar -C "$WORK/site" -xf -
cp "$METADATA" "$WORK/site/series/metadata"
cp "$ROOT/lab/viewer-shell/drive.js" "$WORK/lab/"
"$HERE/libs.sh" arm64-v8a x86_64 | tee "$DIR/libs.txt"
(cd "$ROOT/lab/page-whole/android" && SITE="$WORK/site" LAB="$WORK/lab" $GRADLE assembleDebug)
cp "$ROOT/lab/page-whole/android/app/build/outputs/apk/debug/app-debug.apk" "$DIR/page-whole.apk"
