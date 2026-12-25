#!/usr/bin/env bash
# Builds the probe, runs every check of docs/native/evidence/ios-shell.md on each simulator runtime, writes out/rows.jsonl.
#   lab/devices/ios-shell-probe/run.sh DAV1D_DIR RUNTIME...     (macOS with Xcode; DAV1D_DIR holds simd-mt.js and .wasm)
# DEVICE names the simulated device type; rows.jsonl's runtimes are described in runtimes.jsonl.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
DAV1D=$1; shift
RUNTIMES=("$@")
OUT="${OUT:-$HERE/out}"
ROUNDS="${ROUNDS:-3}"
SEED=20261222
DEVICE="${DEVICE:-iPhone 16}"
HOST=probe-host.test
PORT=8443
BUILD="$OUT/build"
mkdir -p "$BUILD"
: >"$OUT/rows.jsonl"

page="$BUILD/page"
mkdir -p "$page"
cp "$HERE"/page/* "$HERE/tiny.ivf" "$ROOT/client/decode/wasm/dav1d/dav1d.mjs" "$DAV1D/simd-mt.js" "$DAV1D/simd-mt.wasm" "$page/"

cat >"$BUILD/ca.cnf" <<CNF
[req]
distinguished_name = dn
x509_extensions = ca
prompt = no
[dn]
CN = probe CA
[ca]
basicConstraints = critical,CA:true
keyUsage = critical,keyCertSign
subjectKeyIdentifier = hash
CNF
printf "subjectAltName=DNS:%s\nextendedKeyUsage=serverAuth\nkeyUsage=critical,digitalSignature,keyEncipherment\nauthorityKeyIdentifier=keyid\n" \
  "$HOST" >"$BUILD/host.ext"
openssl req -x509 -sha256 -newkey rsa:2048 -nodes -days 2 -config "$BUILD/ca.cnf" -keyout "$BUILD/ca.key" -out "$BUILD/ca.pem"
openssl req -newkey rsa:2048 -nodes -subj "/CN=$HOST" -keyout "$BUILD/host.key" -out "$BUILD/host.csr" 2>/dev/null
openssl x509 -req -sha256 -in "$BUILD/host.csr" -CA "$BUILD/ca.pem" -CAkey "$BUILD/ca.key" -CAcreateserial -days 2 \
  -extfile "$BUILD/host.ext" -out "$BUILD/host.pem"
openssl x509 -in "$BUILD/ca.pem" -outform der -out "$BUILD/ca.der"

sed 's/probe CA/probe loopback CA/' "$BUILD/ca.cnf" >"$BUILD/loopback-ca.cnf"
printf "subjectAltName=IP:127.0.0.1\nextendedKeyUsage=serverAuth\nkeyUsage=critical,digitalSignature,keyEncipherment\nauthorityKeyIdentifier=keyid\n" \
  >"$BUILD/loopback.ext"
openssl req -x509 -sha256 -newkey rsa:2048 -nodes -days 2 -config "$BUILD/loopback-ca.cnf" \
  -keyout "$BUILD/loopback-ca.key" -out "$BUILD/loopback-ca.pem"
openssl req -newkey rsa:2048 -nodes -subj "/CN=127.0.0.1" -keyout "$BUILD/loopback.key" -out "$BUILD/loopback.csr" 2>/dev/null
openssl x509 -req -sha256 -in "$BUILD/loopback.csr" -CA "$BUILD/loopback-ca.pem" -CAkey "$BUILD/loopback-ca.key" \
  -CAcreateserial -days 2 -extfile "$BUILD/loopback.ext" -out "$BUILD/loopback.pem"
openssl x509 -in "$BUILD/loopback-ca.pem" -outform der -out "$BUILD/loopback-ca.der"
openssl pkcs12 -export -passout pass:probe -certpbe PBE-SHA1-3DES -keypbe PBE-SHA1-3DES -macalg sha1 \
  -inkey "$BUILD/loopback.key" -in "$BUILD/loopback.pem" -out "$BUILD/loopback.p12"

build_app() {
  local name=$1 bundle=$2 localnet=$3 app="$BUILD/$1/Probe.app"
  mkdir -p "$app"
  python3 -I - "$app/Info.plist" "$bundle" "$localnet" <<'PY'
import plistlib, sys
path, bundle, localnet = sys.argv[1:]
info = {"CFBundleIdentifier": bundle, "CFBundleExecutable": "Probe", "CFBundleName": "Probe",
        "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.0", "CFBundleVersion": "1",
        "CFBundleSupportedPlatforms": ["iPhoneSimulator"], "MinimumOSVersion": "17.0", "UIDeviceFamily": [1],
        "LSRequiresIPhoneOS": True, "UILaunchScreen": {},
        "UIApplicationSceneManifest": {"UIApplicationSupportsMultipleScenes": False, "UISceneConfigurations": {
            "UIWindowSceneSessionRoleApplication": [{"UISceneDelegateClassName": "SceneDelegate"}]}}}
if localnet == "1":
    info["NSAppTransportSecurity"] = {"NSAllowsLocalNetworking": True}
plistlib.dump(info, open(path, "wb"))
PY
  xcrun --sdk iphonesimulator swiftc -O -parse-as-library -target "$(uname -m)-apple-ios17.0-simulator" \
    "$HERE/Probe.swift" -o "$app/Probe"
  cp -R "$page" "$app/page"
  cp "$BUILD/ca.der" "$BUILD/loopback-ca.der" "$BUILD/loopback.p12" "$app/"
  codesign --force --sign - "$app"
}
build_app plain net.wtpacs.iosshellprobe 0
build_app localnet net.wtpacs.iosshellprobe.localnet 1

python3 -I "$HERE/serve.py" "$page" "$BUILD/host.pem" "$BUILD/host.key" "$PORT" &
SERVER=$!
trap 'kill $SERVER; for d in "${DEVICES[@]:-}"; do xcrun simctl delete "$d" || true; done' EXIT

xcrun simctl list runtimes -j | python3 -I -c '
import json, plistlib, subprocess, sys
xcode = subprocess.run(["xcodebuild", "-version"], capture_output=True, text=True).stdout.split("\n")[0]
sdk = subprocess.run(["xcrun", "--sdk", "iphonesimulator", "--show-sdk-version"], capture_output=True, text=True).stdout.strip()
for r in json.load(sys.stdin)["runtimes"]:
    if r["identifier"].rsplit(".", 1)[-1] in sys.argv[2:]:
        plist = r["runtimeRoot"] + "/System/Library/Frameworks/WebKit.framework/Info.plist"
        webkit = plistlib.load(open(plist, "rb"))["CFBundleVersion"]
        print(json.dumps({"runtime": r["identifier"].rsplit(".", 1)[-1], "version": r["version"], "build": r["buildversion"],
                          "webkit": webkit, "xcode": xcode, "sdk": sdk, "device": sys.argv[1]}))' "$DEVICE" "${RUNTIMES[@]}" \
  | tee "$OUT/runtimes.jsonl"

DEVICES=()
for runtime in "${RUNTIMES[@]}"; do
  d=$(xcrun simctl create "probe-$runtime" "$DEVICE" "com.apple.CoreSimulator.SimRuntime.$runtime")
  DEVICES+=("$d")
  xcrun simctl boot "$d"
  xcrun simctl bootstatus "$d" -b >/dev/null
  xcrun simctl keychain "$d" add-root-cert "$BUILD/ca.pem"
  xcrun simctl install "$d" "$BUILD/plain/Probe.app"
  xcrun simctl install "$d" "$BUILD/localnet/Probe.app"
done

url_of() {
  local net="https://$HOST:$PORT" loop="http://127.0.0.1:8765"
  case $1 in
    i1) echo "probe://app/iso/probe.html?run=memory" ;;
    i1b) echo "$net/iso/probe.html?run=memory" ;;
    i2) echo "$net/probe.html?run=memory" ;;
    i1c-plain) echo "probe://app/iso/probe.html?run=threads&global=0" ;;
    i1c-global) echo "probe://app/iso/probe.html?run=threads&global=1" ;;
    i3 | i3-localnet) echo "probe://app/probe.html?run=socket&port={port}" ;;
    i4) echo "$net/probe.html?run=socket&port={port}" ;;
    i5) echo "probe://app/probe.html?run=stream" ;;
    w2 | w2-localnet) echo "$loop/iso/probe.html?run=memory" ;;
    w2c-plain) echo "$loop/iso/probe.html?run=threads&global=0" ;;
    w2c-global) echo "$loop/iso/probe.html?run=threads&global=1" ;;
    w2-socket) echo "$loop/iso/probe.html?run=socket&port={port}" ;;
    w4) echo "$net/iso/probe.html?run=socket&tls=1&port={wssport}" ;;
  esac
}

run_check() {
  local device=$1 runtime=$2 round=$3 check=$4 bundle=net.wtpacs.iosshellprobe result
  case $check in i3-localnet | w2-localnet | w2c-* | w2-socket) bundle=net.wtpacs.iosshellprobe.localnet ;; esac
  local file="$(xcrun simctl get_app_container "$device" "$bundle" data)/Documents/result.json"
  rm -f "$file"
  xcrun simctl launch --terminate-running-process "$device" "$bundle" --url "$(url_of "$check")" >/dev/null
  result='"timeout"'
  for _ in $(seq 60); do
    if [[ -s $file ]]; then result=$(cat "$file"); break; fi
    sleep 1
  done
  xcrun simctl terminate "$device" "$bundle" || true
  printf '{"runtime":"%s","round":%s,"check":"%s","result":%s}\n' "$runtime" "$round" "$check" "$result" >>"$OUT/rows.jsonl"
  echo "$runtime round $round $check: $(head -c 160 <<<"$result")"
}

CHECKS=(i1 i1b i1c-plain i1c-global i2 i3 i3-localnet i4 i5 w2 w2-localnet w2c-plain w2c-global w2-socket w4)
for round in $(seq "$ROUNDS"); do
  order=$(python3 -I -c 'import random,sys; c=sys.argv[2:]; random.Random(int(sys.argv[1])).shuffle(c); print(*c)' \
    $((SEED + round)) "${CHECKS[@]}")
  for k in "${!RUNTIMES[@]}"; do
    for check in $order; do run_check "${DEVICES[$k]}" "${RUNTIMES[$k]}" "$round" "$check"; done
  done
done
python3 -I "$HERE/verdict.py" "$OUT/rows.jsonl"
