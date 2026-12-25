#!/usr/bin/env bash
# The visits of docs/app/evidence/leanest-link-on-the-iphone.md on each simulator runtime: the lean channels visit and the
# WebTransport visit once, then ROUNDS rounds of the https visit and the load visit; rows to OUT/rows.jsonl, the channels
# to OUT/ios-lean-<runtime>.json.
#   lab/viewer-shell/ios/lean.sh SERIES.sbnd METADATA.json RUNTIME...   macOS with Xcode; as run.sh needs, HOST in
#   /etc/hosts naming this machine's address, and PYTHON= a Python with aioquic 1.2.0; SETUP=1 leaves the channels visit out
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2
shift 2
RUNTIMES=("$@")
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-3}"
HOST="${HOST:-probe-host.test}"
HTTPS_PORT=8443
WT_PORT=8444
BUNDLE=net.wtpacs.viewershell
export LINK=scheme
: >"$OUT/rows.jsonl"

source "$HERE/../serve.sh"
DEVICES=()
trap 'kill "${SERVED[@]}" 2>/dev/null || true; for d in "${DEVICES[@]:-}"; do [[ -n $d ]] && xcrun simctl delete "$d" || true; done' EXIT
serve "$SBND" "$METADATA" "$OUT/host"
CHANNELS="$HERE/../channels"
mkdir -p "$SITE/channels"
cp "$CHANNELS"/{index.html,page.js,worker.js,frames.js,side.js,https.html,https.js} "$SITE/channels/"
python3 -I "$CHANNELS/schedule.py" ios-lean >"$SITE/channels/schedule.json"

BUILD="$OUT/build"
mkdir -p "$BUILD"
printf '[req]\ndistinguished_name = dn\nx509_extensions = ca\nprompt = no\n[dn]\nCN = lean CA\n[ca]\nbasicConstraints = critical,CA:true\nkeyUsage = critical,keyCertSign\nsubjectKeyIdentifier = hash\n' >"$BUILD/ca.cnf"
printf 'subjectAltName=DNS:%s\nextendedKeyUsage=serverAuth\nkeyUsage=critical,digitalSignature,keyEncipherment\nauthorityKeyIdentifier=keyid\n' "$HOST" >"$BUILD/host.ext"
"${OPENSSL:-openssl}" req -x509 -sha256 -newkey rsa:2048 -nodes -days 2 -config "$BUILD/ca.cnf" -keyout "$BUILD/ca.key" -out "$BUILD/ca.pem" 2>/dev/null
"${OPENSSL:-openssl}" req -newkey rsa:2048 -nodes -subj "/CN=$HOST" -keyout "$BUILD/host.key" -out "$BUILD/host.csr" 2>/dev/null
"${OPENSSL:-openssl}" x509 -req -sha256 -in "$BUILD/host.csr" -CA "$BUILD/ca.pem" -CAkey "$BUILD/ca.key" -CAcreateserial -days 2 \
  -extfile "$BUILD/host.ext" -out "$BUILD/host.pem" 2>/dev/null
"${OPENSSL:-openssl}" x509 -in "$BUILD/ca.pem" -outform der -out "$BUILD/ca.der"
python3 -I "$ROOT/lab/devices/ios-shell-probe/serve.py" "$CHANNELS" "$BUILD/host.pem" "$BUILD/host.key" "$HTTPS_PORT" \
  >"$OUT/host/https.log" 2>&1 &
SERVED+=($!)
"${PYTHON:-python3}" "$ROOT/lab/devices/features-probe/wt_server.py" "$BUILD/host.pem" "$BUILD/host.key" "$WT_PORT" --max-sessions >"$OUT/host/wt.log" 2>&1 &
SERVED+=($!)

app="$BUILD/Shell.app"
rm -rf "$app" && mkdir -p "$app"
python3 -I - "$app/Info.plist" "$BUNDLE" <<'PY'
import plistlib, sys
path, bundle = sys.argv[1:]
plistlib.dump({"CFBundleIdentifier": bundle, "CFBundleExecutable": "Shell", "CFBundleName": "Shell",
               "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.0", "CFBundleVersion": "1",
               "CFBundleSupportedPlatforms": ["iPhoneSimulator"], "MinimumOSVersion": "17.0", "UIDeviceFamily": [1],
               "LSRequiresIPhoneOS": True, "UILaunchScreen": {},
               "NSAppTransportSecurity": {"NSAllowsLocalNetworking": True}}, open(path, "wb"))
PY
xcrun --sdk iphonesimulator swiftc -O -parse-as-library -target "$(uname -m)-apple-ios17.0-simulator" \
  "$HERE/Shell.swift" "$HERE/Channels.swift" -o "$app/Shell"
cp -R "$SITE" "$app/site"
cp "$HERE/../drive.js" "$HERE/../load.js" "$BUILD/ca.der" "$app/"
codesign --force --sign - "$app"

for runtime in "${RUNTIMES[@]}"; do
  d=$(xcrun simctl create "lean-$runtime" "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$runtime")
  DEVICES+=("$d")
  xcrun simctl boot "$d"
  xcrun simctl bootstatus "$d" -b >/dev/null
  xcrun simctl keychain "$d" add-root-cert "$BUILD/ca.pem"
  xcrun simctl install "$d" "$app"
done

documents() { echo "$(xcrun simctl get_app_container "$1" "$BUNDLE" data)/Documents"; }

# Launches one visit and prints Documents/$3.json once written, or "timeout" after $4 seconds.
visit() {
  local d=$1 kind=$2 file=$3 seconds=$4
  shift 4
  rm -f "$(documents "$d")/$file.json"
  xcrun simctl launch --terminate-running-process "$d" "$BUNDLE" --visit "$kind" "$@" >/dev/null
  local path="$(documents "$d")/$file.json"
  for _ in $(seq "$seconds"); do
    if [[ -s $path ]]; then cat "$path"; xcrun simctl terminate "$d" "$BUNDLE" || true; return; fi
    sleep 1
  done
  echo '"timeout"'
  xcrun simctl terminate "$d" "$BUNDLE" || true
}

row() {
  printf '{"runtime": "%s", "round": %s, "visit": "%s", "order": "%s", "result": %s}\n' "$1" "$2" "$3" "$4" "$5" >>"$OUT/rows.jsonl"
  echo "$1 round $2 $3 $4: $(head -c 160 <<<"$5")"
}

for k in "${!RUNTIMES[@]}"; do
  d=${DEVICES[$k]} r=${RUNTIMES[$k]}
  if [[ -z ${SETUP:-} ]]; then
    visit "$d" channels channels 1800 --page /channels/index.html >"$OUT/ios-lean-$r.json"
    echo "$r channels: $(wc -c <"$OUT/ios-lean-$r.json") B"
  fi
  row "$r" 1 wt - "$(visit "$d" wt wt 900 --url "https://$HOST:$HTTPS_PORT/wt.html?wt=https://$HOST:$WT_PORT/wt")"
done

for round in $(seq "$ROUNDS"); do
  for k in "${!RUNTIMES[@]}"; do
    d=${DEVICES[$k]} r=${RUNTIMES[$k]}
    order=$(python3 -I -c 'import random, sys; p = ["idle", "wheel", "slider"]; random.Random(20261225 + int(sys.argv[1])).shuffle(p); print(",".join(p))' "$round$k")
    row "$r" "$round" https-isolated - "$(visit "$d" https https 60 --url "https://$HOST:$HTTPS_PORT/iso/https.html")"
    row "$r" "$round" https-plain - "$(visit "$d" https https 60 --url "https://$HOST:$HTTPS_PORT/https.html")"
    row "$r" "$round" load "$order" "$(visit "$d" load load 240 --page "/client/viewer/index.html?preset=on-demand&client=app" --order "$order")"
  done
done
