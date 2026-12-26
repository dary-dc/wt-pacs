#!/usr/bin/env bash
# The kit android.sh runs from, on the emulator and on a phone: the shell's APK with this tree's site, the series'
# server (its path samples built in, off unless asked) and the relay for both Android ABIs (the shell's native part in the APK for both), the certificate and the relay's key the APK names, the series, and SHA256SUMS over them.
# docs/app/evidence/link-total-cost.md §On a phone
#   lab/link-total-cost/kit.sh SERIES.sbnd METADATA.json KIT   GRADLE= the gradle command; NDK= the NDK's root;
#   client/transport/ts/dist built
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
SBND="$(realpath "$1")" METADATA="$(realpath "$2")"
KIT="$(mkdir -p "$3" && cd "$3" && pwd)"
OPENSSL=${OPENSSL:-openssl}
# preadv2 is in bionic from API 33 (the server's read path).
API=33

mkdir -p "$KIT/cert" "$KIT/series"
"$OPENSSL" req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$KIT/cert/key.pem" -out "$KIT/cert/cert.pem" -days 13 -nodes \
  -subj '/CN=localhost' -addext 'basicConstraints=critical,CA:FALSE' -addext 'keyUsage=critical,digitalSignature' \
  -addext 'extendedKeyUsage=serverAuth' -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1' 2>/dev/null
hash="$("$OPENSSL" x509 -in "$KIT/cert/cert.pem" -outform DER | "$OPENSSL" dgst -sha256 | awk '{print $NF}')"
cp "$SBND" "$KIT/series/"
cp "$METADATA" "$KIT/series/metadata.json"

source "$ROOT/lab/viewer-shell/serve.sh"
site "$METADATA" "$KIT/build/site"
"$OPENSSL" rand -hex 16 >"$KIT/cert/relay-key"
printf '{"wt_url": "https://127.0.0.1:4433/", "cert_sha256": "%s", "client": "ts", "ws_url": "ws://127.0.0.1:47100/?key=%s"}\n' \
  "$hash" "$(cat "$KIT/cert/relay-key")" \
  >"$SITE/wt/dev-transport.json"
CLANG="${NDK:?the NDK root}/toolchains/llvm/prebuilt/linux-x86_64/bin"
LIBS="$ROOT/lab/viewer-shell/android/app/jniLibs"
for abi in x86_64 aarch64; do
  t=$abi-linux-android u=${abi}_linux_android
  env=(env "CC_$u=$CLANG/$t$API-clang" "AR_$u=$CLANG/llvm-ar" "CARGO_TARGET_${u^^}_LINKER=$CLANG/$t$API-clang")
  (cd "$ROOT" && "${env[@]}" cargo build -q --release --target "$t" --no-default-features --features telemetry -p series-server)
  (cd "$ROOT/lab" && "${env[@]}" cargo build -q --release --target "$t" -p loopback-relay)
  # The shell's native part, the app's own QUIC: lab/viewer-shell/android/carrier.
  (cd "$ROOT/lab" && "${env[@]}" cargo rustc -q --release --target "$t" -p viewer-shell-carrier --crate-type cdylib)
  mkdir -p "$KIT/bin/$abi" "$LIBS/$([[ $abi == aarch64 ]] && echo arm64-v8a || echo x86_64)"
  cp "$ROOT/target/$t/release/series-server" "$ROOT/target/$t/release/loopback-relay" "$KIT/bin/$abi/"
  cp "$ROOT/target/$t/release/libviewer_shell_carrier.so" "$LIBS/$([[ $abi == aarch64 ]] && echo arm64-v8a || echo x86_64)/"
done

mkdir -p "$KIT/build/drive" && cp "$ROOT/lab/viewer-shell/drive.js" "$ROOT/lab/viewer-shell/progress.js" "$KIT/build/drive/"
(cd "$ROOT/lab/viewer-shell/android" && SITE="$SITE" DRIVE="$KIT/build/drive" $GRADLE assembleDebug)
cp "$ROOT/lab/viewer-shell/android/app/build/outputs/apk/debug/app-debug.apk" "$KIT/shell.apk"
rm -rf "$KIT/build"
(cd "$KIT" && find . -type f ! -name SHA256SUMS | sort | xargs sha256sum >SHA256SUMS)
echo "kit: $KIT, certificate valid to $("$OPENSSL" x509 -in "$KIT/cert/cert.pem" -noout -enddate | cut -d= -f2)"
