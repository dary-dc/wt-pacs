#!/usr/bin/env bash
# The visits of docs/app/evidence/page-whole-iphone.md §Protocol on one simulator, rows appended to OUT/rows.jsonl.
#   lab/page-whole/ios/run.sh SERIES.sbnd METADATA.json RUNTIME    macOS with Xcode, sudo (pf); series-server built
#   --release, LIB= the folder of the relay's libloopback_relay.a for the simulator, client/transport/ts/dist built;
#   OPENSSL= an OpenSSL 3. ROUNDS (3); VISITS= a list of visits run once in that order in place of the rounds (a mutant's).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2 RUNTIME=$3
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
BUNDLE=net.wtpacs.pagewhole
SERVER_PORT=4433
BIN="${CARGO_TARGET_DIR:-$ROOT/target}/release"
OPENSSL="${OPENSSL:-openssl}"

"$OPENSSL" req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$OUT/key.pem" -out "$OUT/cert.pem" -days 2 -nodes \
  -subj '/CN=localhost' -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1' 2>/dev/null
NO_COLOR=1 "$BIN/series-server" --port "$SERVER_PORT" --series "$SBND" --raw-quic --websocket --cert-pem "$OUT/cert.pem" \
  --key-pem "$OUT/key.pem" > "$OUT/server.out" 2> "$OUT/server.log" &
SERVER=$!
DEVICE=
trap 'kill $SERVER 2>/dev/null || true; sudo pfctl -d 2>/dev/null || true; [[ -z $DEVICE ]] || xcrun simctl delete "$DEVICE" || true' EXIT
until grep -q '^cert_sha256=' "$OUT/server.out"; do kill -0 $SERVER; sleep 0.2; done
hash=$(sed -n 's/^cert_sha256=//p' "$OUT/server.out")

# The app as the product's host would serve its page (server/dev-server.py), and the transport file the app completes
# with the relay's ws_url; the simulator shares the host's loopback.
app="$OUT/build/PageWhole.app"
rm -rf "$app" && mkdir -p "$app/site/series" "$app/site/wt"
{ git -C "$ROOT" ls-files client lab/viewer lab/frame-clock | grep -E '\.(js|html|css|wasm|sha256)$' | grep -vE '^client/(contract|native)/|\.test\.'
  echo client/transport/ts/dist/ws-session.js; } | tar -C "$ROOT" -cf - -T - | tar -C "$app/site" -xf -
cp "$METADATA" "$app/site/series/metadata"
printf '{"wt_url": "https://127.0.0.1:%s/", "cert_sha256": "%s"}\n' "$SERVER_PORT" "$hash" > "$app/site/wt/dev-transport.json"
cp "$ROOT/lab/viewer-shell/drive.js" "$HERE/heights.js" "$app/"
python3 -I - "$app/Info.plist" "$BUNDLE" <<'PY'
import plistlib, sys
path, bundle = sys.argv[1:]
plistlib.dump({"CFBundleIdentifier": bundle, "CFBundleExecutable": "PageWhole", "CFBundleName": "PageWhole",
               "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.0", "CFBundleVersion": "1",
               "CFBundleSupportedPlatforms": ["iPhoneSimulator"], "MinimumOSVersion": "17.0", "UIDeviceFamily": [1],
               "LSRequiresIPhoneOS": True, "UILaunchScreen": {},
               "NSAppTransportSecurity": {"NSAllowsLocalNetworking": True}}, open(path, "wb"))
PY
xcrun --sdk iphonesimulator swiftc -O -parse-as-library -target "$(uname -m)-apple-ios17.0-simulator" \
  -import-objc-header "$HERE/relay.h" "$HERE/App.swift" "$HERE/Lab.swift" -L "$LIB" -lloopback_relay -o "$app/PageWhole"
codesign --force --sign - "$app"

DEVICE=$(xcrun simctl create page-whole "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$RUNTIME")
xcrun simctl boot "$DEVICE"
xcrun simctl bootstatus "$DEVICE" -b > /dev/null
xcrun simctl install "$DEVICE" "$app"
docs() { echo "$(xcrun simctl get_app_container "$DEVICE" "$BUNDLE" data)/Documents"; }

# Waits up to $2 seconds for Documents/$1.json and prints it, else the events so far as a timeout.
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

# What another process on the device's loopback is answered at the relay's door while the page is open; the page's own
# files have no door to knock on (WKURLSchemeHandler, in the app's process).
doors() {
  local port upgrade
  port=$(lsof -nP -a -c PageWhole -iTCP@127.0.0.1 -sTCP:LISTEN -Fn | sed -n 's/^n.*://p' | head -1)
  upgrade() { curl -s -o /dev/null -w '%{http_code}' --max-time 5 -H 'Connection: Upgrade' -H 'Upgrade: websocket' \
    -H 'Sec-WebSocket-Version: 13' -H 'Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==' "http://127.0.0.1:$port/$1" || true; }
  printf '{"relay_port": "%s", "relay_no_key": "%s", "relay_wrong_key": "%s"}' "$port" "$(upgrade '?ask=fill:0-1')" "$(upgrade '?key=0&ask=fill:0-1')"
}

udp() {
  if [[ $1 == dropped ]]; then echo "block drop quick proto udp from any to any port $SERVER_PORT" | sudo pfctl -q -f - && sudo pfctl -q -e || true
  else sudo pfctl -q -d 2>/dev/null || true; fi
}

row() {
  printf '{"runtime": "%s", "round": %s, "visit": "%s", "udp": "%s", "result": %s, "relay_log": %s}\n' "$RUNTIME" "$1" "$2" "$3" "$4" \
    "$(tail -40 "$(docs)/relay.log" 2>/dev/null | python3 -I -c 'import json, sys; print(json.dumps(sys.stdin.read().splitlines()))')" >> "$OUT/rows.jsonl"
  echo "round $1 $2 udp=$3: $(head -c 240 <<<"$4")"
}

visit() {
  local round=$1 name=$2 udp=${3:-passing} result
  xcrun simctl terminate "$DEVICE" "$BUNDLE" 2>/dev/null || true
  xcrun simctl uninstall "$DEVICE" "$BUNDLE" && xcrun simctl install "$DEVICE" "$app"
  udp "$udp"
  start "$name"
  case $name in
    fill | on-demand) result=$(wait_for "$name" 420) ;;
    first) result=$(wait_for first 120) ;;
    return)
      local before open back
      before=$(wait_for return 240)
      open=$(doors)
      xcrun simctl launch "$DEVICE" com.apple.Preferences > /dev/null
      sleep 60
      xcrun simctl launch "$DEVICE" "$BUNDLE" > /dev/null
      back=$(ask after)
      result=$(printf '{"before": %s, "doors": %s, "after": %s}' "$before" "$open" "$back") ;;
  esac
  row "$round" "$name" "$udp" "$result"
  xcrun simctl terminate "$DEVICE" "$BUNDLE" 2>/dev/null || true
  udp passing
  return 0
}

if [[ -n ${VISITS:-} ]]; then
  for v in $VISITS; do visit 1 "${v%%:*}" "$([[ $v == *:dropped ]] && echo dropped || echo passing)"; done
  exit 0
fi
for round in $(seq "${ROUNDS:-3}"); do
  # Each round's visits in an order seeded before the run, the UDP arms interleaved with the rest.
  for v in $(python3 -I -c "import random, sys; r = random.Random(20261226 + int(sys.argv[1]))
print(*r.sample(['fill', 'on-demand', 'on-demand:dropped', 'first', 'first:dropped', 'return'], 6))" "$round"); do
    visit "$round" "${v%%:*}" "$([[ $v == *:dropped ]] && echo dropped || echo passing)"
  done
done
