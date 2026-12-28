#!/usr/bin/env bash
# The whole app for one series, release and debug, each with every link: DIR/page-whole.apk (release, signed with a key
# made here, not debuggable), DIR/page-whole-debug.apk, DIR/sums.txt.
#   lab/page-whole/phone/build.sh METADATA.json DIR    GRADLE= the gradle command; APKSIGNER=; app/jniLibs/<abi>/*.so and
#   client/transport/ts/dist built
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
APP="$ROOT/lab/page-whole/android"
METADATA="$(realpath "$1")" DIR="$(mkdir -p "$2" && cd "$2" && pwd)"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

# The page's tree as lab/page-whole/android/links.sh makes it, the link-cost page beside it; the transport file is the
# app's own placeholder, completed at each start.
mkdir -p "$WORK/site/series" "$WORK/site/wt" "$WORK/lab"
{ git -C "$ROOT" ls-files client lab/viewer lab/frame-clock lab/paint-settle lab/link-total-cost | grep -E '\.(js|html|css|wasm|sha256)$' |
    grep -vE '^client/(contract|native)/|\.test\.'
  echo client/transport/ts/dist/session.js; echo client/transport/ts/dist/ws-session.js; echo client/transport/ts/dist/app-session.js; } |
  tar -C "$ROOT" -cf - -T - | tar -C "$WORK/site" -xf -
cp "$METADATA" "$WORK/site/series/metadata"
echo '{"wt_url": "https://10.0.2.2:4433/", "cert_sha256": "0"}' > "$WORK/site/wt/dev-transport.json"
cp "$ROOT/lab/viewer-shell/drive.js" "$WORK/lab/"
(cd "$APP" && SITE="$WORK/site" LAB="$WORK/lab" $GRADLE assembleRelease assembleDebug)
keytool -genkeypair -keystore "$WORK/lab.jks" -storepass labkit -keypass labkit -alias lab -keyalg EC -groupname secp256r1 \
  -validity 30 -dname CN=lab > /dev/null 2>&1
$APKSIGNER sign --ks "$WORK/lab.jks" --ks-pass pass:labkit --out "$DIR/page-whole.apk" "$APP/app/build/outputs/apk/release/app-release-unsigned.apk"
cp "$APP/app/build/outputs/apk/debug/app-debug.apk" "$DIR/page-whole-debug.apk"
(cd "$DIR" && sha256sum page-whole.apk page-whole-debug.apk > sums.txt)
