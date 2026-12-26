#!/usr/bin/env bash
# The visits of docs/app/evidence/shell-flutter.md §Protocol on one simulator, the plain shell and the Flutter app
# interleaved, rows appended to OUT/rows.jsonl.
#   lab/shells/flutter/ios/run.sh SERIES.sbnd METADATA.json RUNTIME    in the plain shells' tree; macOS with Xcode,
#   flutter on PATH; series-server built --release; LIB= the folder of libloopback_relay.a for the simulator;
#   client/transport/ts/dist built; the template filled in (flutter create); OPENSSL= an OpenSSL 3. ROUNDS (2);
#   ARMS (plain flutter); VISITS= a list of visits run once for each arm in place of the rounds (a mutant's run).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
APP="$(cd "$HERE/.." && pwd)"
ROOT="$(cd "$APP/../../.." && pwd)"
PLAIN="$ROOT/lab/page-whole/ios"
SBND=$1 METADATA=$2 RUNTIME=$3
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
SERVER_PORT=4433
BIN="${CARGO_TARGET_DIR:-$ROOT/target}/release"
OPENSSL="${OPENSSL:-openssl}"
# Each arm's bundle, process and app (macOS's bash has no associative arrays).
arm() {
  ARM=$1
  case $1 in
    plain) BUNDLE=net.wtpacs.pagewhole PROCESS=PageWhole ;;
    flutter) BUNDLE=net.wtpacs.shellFlutter PROCESS=Runner ;;
  esac
  APP_DIR="$OUT/build/$PROCESS.app"
}

"$OPENSSL" req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$OUT/key.pem" -out "$OUT/cert.pem" -days 2 -nodes \
  -subj '/CN=localhost' -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1' 2>/dev/null
NO_COLOR=1 "$BIN/series-server" --port "$SERVER_PORT" --series "$SBND" --raw-quic --websocket --cert-pem "$OUT/cert.pem" \
  --key-pem "$OUT/key.pem" > "$OUT/server.out" 2> "$OUT/server.log" &
SERVER=$!
DEVICE=
trap 'kill $SERVER 2>/dev/null || true; [[ -z $DEVICE ]] || xcrun simctl delete "$DEVICE" || true' EXIT
until grep -q '^cert_sha256=' "$OUT/server.out"; do kill -0 $SERVER; sleep 0.2; done
hash=$(sed -n 's/^cert_sha256=//p' "$OUT/server.out")

# The page's files, the transport file and the lab's script, laid into an app as the plain shell's run.sh does.
site() {
  mkdir -p "$1/site/series" "$1/site/wt"
  { git -C "$ROOT" ls-files client lab/viewer lab/frame-clock | grep -E '\.(js|html|css|wasm|sha256)$' | grep -vE '^client/(contract|native)/|\.test\.'
    echo client/transport/ts/dist/ws-session.js; } | tar -C "$ROOT" -cf - -T - | tar -C "$1/site" -xf -
  cp "$METADATA" "$1/site/series/metadata"
  printf '{"wt_url": "https://127.0.0.1:%s/", "cert_sha256": "%s"}\n' "$SERVER_PORT" "$hash" > "$1/site/wt/dev-transport.json"
  cp "$ROOT/lab/viewer-shell/drive.js" "$1/"
}

mkdir -p "$OUT/build"
for a in ${ARMS:-plain flutter}; do
  arm "$a"
  app=$APP_DIR
  rm -rf "$app"
  case $a in
    plain)
      mkdir -p "$app" && site "$app"
      python3 -I - "$app/Info.plist" <<'PY'
import plistlib, sys
plistlib.dump({"CFBundleIdentifier": "net.wtpacs.pagewhole", "CFBundleExecutable": "PageWhole", "CFBundleName": "PageWhole",
               "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.0", "CFBundleVersion": "1",
               "CFBundleSupportedPlatforms": ["iPhoneSimulator"], "MinimumOSVersion": "17.0", "UIDeviceFamily": [1],
               "LSRequiresIPhoneOS": True, "UILaunchScreen": {},
               "NSAppTransportSecurity": {"NSAllowsLocalNetworking": True}}, open(sys.argv[1], "wb"))
PY
      xcrun --sdk iphonesimulator swiftc -O -parse-as-library -target "$(uname -m)-apple-ios17.0-simulator" \
        -import-objc-header "$PLAIN/relay.h" "$PLAIN/App.swift" "$PLAIN/Lab.swift" -L "$LIB" -lloopback_relay -o "$app/PageWhole" ;;
    flutter)
      # The plain shell's App.swift without its own @main app, and its Lab.swift, beside this app's Shell.swift.
      { cat "$APP/ios/Shell.swift"; sed '/^@main/,$d' "$PLAIN/App.swift"; cat "$PLAIN/Lab.swift"; } > "$APP/ios/Runner/AppDelegate.swift"
      cp "$PLAIN/relay.h" "$APP/ios/Runner/"
      grep -q relay.h "$APP/ios/Runner/Runner-Bridging-Header.h" || echo '#include "relay.h"' >> "$APP/ios/Runner/Runner-Bridging-Header.h"
      mkdir -p "$APP/ios/relay" && cp "$LIB/libloopback_relay.a" "$APP/ios/relay/"
      plutil -replace NSAppTransportSecurity -json '{"NSAllowsLocalNetworking": true}' "$APP/ios/Runner/Info.plist"
      # A simulator runs Flutter in debug only (JIT); the app is launched by simctl, not by the flutter tool.
      (cd "$APP" && flutter build ios --simulator --debug > "$OUT/flutter-build.log" 2>&1) || { tail -60 "$OUT/flutter-build.log"; exit 1; }
      cp -R "$APP/build/ios/iphonesimulator/Runner.app" "$app"
      site "$app" ;;
  esac
  codesign --force --sign - "$app"
done

DEVICE=$(xcrun simctl create shell-flutter "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$RUNTIME")
xcrun simctl boot "$DEVICE"
xcrun simctl bootstatus "$DEVICE" -b > /dev/null
docs() { echo "$(xcrun simctl get_app_container "$DEVICE" "$BUNDLE" data)/Documents"; }

wait_for() {
  local f; f="$(docs)/$1.json"
  for _ in $(seq "$2"); do
    [[ -s $f ]] && { cat "$f"; return; }
    sleep 1
  done
  echo "{\"timeout\": $(cat "$(docs)/events.json" 2>/dev/null || echo null)}"
}

start() { xcrun simctl launch --terminate-running-process "$DEVICE" "$BUNDLE" --visit "$1" > /dev/null; }
ask() { echo "$1" > "$(docs)/ask"; wait_for "step-$1" 40; }

# Another process on the Mac at every port the app listens on: the relay's answers 403 without the key; a debug
# Flutter app also listens for its Dart VM service.
doors() {
  local p
  for p in $(lsof -nP -a -c "$PROCESS" -iTCP@127.0.0.1 -sTCP:LISTEN -Fn | sed -n 's/^n.*://p' | sort -u); do
    echo "$p $(curl -s -o /dev/null -w '%{http_code}' --max-time 5 -H 'Connection: Upgrade' -H 'Upgrade: websocket' \
      -H 'Sec-WebSocket-Version: 13' -H 'Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==' "http://127.0.0.1:$p/?ask=fill:0-1" || true)"
  done | python3 -I -c 'import json, sys; print(json.dumps({"listening_no_key": sys.stdin.read().splitlines()}))'
}

# Every process on the Mac holding a UDP socket, its full name: the app's and WebKit's named.
owner() {
  lsof +c 0 -nP -iUDP 2>/dev/null | python3 -I -c 'import json, sys
rows = [l.split() for l in sys.stdin][1:]
print(json.dumps({"app": sys.argv[1], "udp": sorted({f"{r[0]} {r[1]} {r[-1]}" for r in rows if r[0] == sys.argv[1] or "WebKit" in r[0]})}))' "$PROCESS"
}

row() {
  printf '{"arm": "%s", "runtime": "%s", "round": %s, "visit": "%s", "result": %s, "relay_log": %s}\n' "$ARM" "$RUNTIME" "$1" "$2" "$3" \
    "$(tail -40 "$(docs)/relay.log" 2>/dev/null | python3 -I -c 'import json, sys; print(json.dumps(sys.stdin.read().splitlines()))')" >> "$OUT/rows.jsonl"
  echo "$ARM round $1 $2: $(head -c 240 <<<"$3")"
}

visit() {
  local round=$1 name=$2 result
  for b in net.wtpacs.pagewhole net.wtpacs.shellFlutter; do xcrun simctl terminate "$DEVICE" "$b" 2>/dev/null || true; done
  arm "$3"
  xcrun simctl uninstall "$DEVICE" "$BUNDLE" 2>/dev/null || true
  xcrun simctl install "$DEVICE" "$APP_DIR"
  start "$name"
  case $name in
    fill | on-demand) result=$(wait_for "$name" 420) ;;
    return)
      local before open quic back
      before=$(wait_for return 240)
      open=$(doors)
      quic=$(owner)
      xcrun simctl launch "$DEVICE" com.apple.Preferences > /dev/null
      sleep 60
      xcrun simctl launch "$DEVICE" "$BUNDLE" > /dev/null
      back=$(ask after)
      result=$(printf '{"before": %s, "doors": %s, "quic": %s, "after": %s}' "$before" "$open" "$quic" "$back") ;;
  esac
  row "$round" "$name" "$result"
  xcrun simctl terminate "$DEVICE" "$BUNDLE" 2>/dev/null || true
  return 0
}

if [[ -n ${VISITS:-} ]]; then
  for a in ${ARMS:-plain flutter}; do for v in $VISITS; do visit 1 "$v" "$a"; done; done
  exit 0
fi
for round in $(seq "${ROUNDS:-2}"); do
  # Every arm and visit of the round in an order seeded before the run.
  for v in $(python3 -I -c "import random, sys; r = random.Random(20261227 + int(sys.argv[1]))
v = [f'{a}:{k}' for a in sys.argv[2].split() for k in ['fill', 'on-demand', 'return']]; print(*r.sample(v, len(v)))" "$round" "${ARMS:-plain flutter}"); do
    visit "$round" "${v#*:}" "${v%%:*}"
  done
done
