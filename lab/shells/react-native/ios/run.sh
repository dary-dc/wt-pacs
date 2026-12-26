#!/usr/bin/env bash
# The trial of docs/app/evidence/shell-react-native.md §Trial on one simulator: the plain shell (lab/page-whole/ios) and
# the React Native app, the same visits interleaved in a seeded order, rows appended to OUT/rows.jsonl.
#   lab/shells/react-native/ios/run.sh SERIES.sbnd METADATA.json RUNTIME    macOS with Xcode and CocoaPods; series-server
#   built --release; LIB= the folder of libloopback_relay.a for the simulator; client/transport/ts/dist built;
#   node_modules installed in ..; OPENSSL= an OpenSSL 3. ROUNDS (2) of ROUND_VISITS ("fill cine return"); VISITS= "arm:visit ..." in place of the rounds.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../../.." && pwd)"
PLAIN="$ROOT/lab/page-whole/ios"
SBND=$1 METADATA=$2 RUNTIME=$3
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
SERVER_PORT=4433
BIN="${CARGO_TARGET_DIR:-$ROOT/target}/release"
OPENSSL="${OPENSSL:-openssl}"
# macOS's bash 3.2 has no associative arrays.
bundle_of() { case $1 in plain) echo net.wtpacs.pagewhole ;; react-native) echo net.wtpacs.rnshell ;; esac; }
exe_of() { case $1 in plain) echo PageWhole ;; react-native) echo Shell ;; esac; }
app_of() { case $1 in plain) echo "$OUT/build/PageWhole.app" ;; react-native) echo "$HERE/build/Build/Products/Release-iphonesimulator/Shell.app" ;; esac; }

"$OPENSSL" req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$OUT/key.pem" -out "$OUT/cert.pem" -days 2 -nodes \
  -subj '/CN=localhost' -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1' 2>/dev/null
NO_COLOR=1 "$BIN/series-server" --port "$SERVER_PORT" --series "$SBND" --raw-quic --websocket --cert-pem "$OUT/cert.pem" \
  --key-pem "$OUT/key.pem" > "$OUT/server.out" 2> "$OUT/server.log" &
SERVER=$!
DEVICE=
trap 'kill $SERVER 2>/dev/null || true; [[ -z $DEVICE ]] || xcrun simctl delete "$DEVICE" || true' EXIT
until grep -q '^cert_sha256=' "$OUT/server.out"; do kill -0 $SERVER; sleep 0.2; done
hash=$(sed -n 's/^cert_sha256=//p' "$OUT/server.out")

# One page tree and transport file, put in each app as the plain shell's run.sh puts them.
SITE="$OUT/site"
rm -rf "$SITE" && mkdir -p "$SITE/series" "$SITE/wt"
{ git -C "$ROOT" ls-files client lab/viewer lab/frame-clock | grep -E '\.(js|html|css|wasm|sha256)$' | grep -vE '^client/(contract|native)/|\.test\.'
  echo client/transport/ts/dist/ws-session.js; } | tar -C "$ROOT" -cf - -T - | tar -C "$SITE" -xf -
cp "$METADATA" "$SITE/series/metadata"
printf '{"wt_url": "https://127.0.0.1:%s/", "cert_sha256": "%s"}\n' "$SERVER_PORT" "$hash" > "$SITE/wt/dev-transport.json"

plain=$(app_of plain)
rm -rf "$plain" && mkdir -p "$plain"
python3 -I - "$plain/Info.plist" <<'PY'
import plistlib, sys
plistlib.dump({"CFBundleIdentifier": "net.wtpacs.pagewhole", "CFBundleExecutable": "PageWhole", "CFBundleName": "PageWhole",
               "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.0", "CFBundleVersion": "1",
               "CFBundleSupportedPlatforms": ["iPhoneSimulator"], "MinimumOSVersion": "17.0", "UIDeviceFamily": [1],
               "LSRequiresIPhoneOS": True, "UILaunchScreen": {},
               "NSAppTransportSecurity": {"NSAllowsLocalNetworking": True}}, open(sys.argv[1], "wb"))
PY
xcrun --sdk iphonesimulator swiftc -O -parse-as-library -target "$(uname -m)-apple-ios17.0-simulator" \
  -import-objc-header "$PLAIN/relay.h" "$PLAIN/App.swift" "$PLAIN/Lab.swift" -L "$LIB" -lloopback_relay -o "$plain/PageWhole"

# The plain shell's scheme handler and visits, its app delegate and view left out: OurPage and React Native's are this app's.
{ sed '/^final class Viewer {/,$d' "$PLAIN/App.swift"; grep -v '^import ' "$PLAIN/Lab.swift"; } > "$HERE/Shell/Plain.swift"
cp "$PLAIN/relay.h" "$HERE/Shell/relay.h"
mkdir -p "$HERE/relay" && cp "$LIB/libloopback_relay.a" "$HERE/relay/"
(cd "$HERE" && pod install > "$OUT/pod-install.log")
xcodebuild -workspace "$HERE/Shell.xcworkspace" -scheme Shell -configuration Release -sdk iphonesimulator -arch "$(uname -m)" \
  -derivedDataPath "$HERE/build" CODE_SIGNING_ALLOWED=NO build > "$OUT/xcodebuild.log" 2>&1 || { tail -60 "$OUT/xcodebuild.log"; exit 1; }
for arm in plain react-native; do
  app=$(app_of $arm)
  rm -rf "$app/site" && cp -R "$SITE" "$app/site" && cp "$ROOT/lab/viewer-shell/drive.js" "$app/"
  codesign --force --sign - "$app"
  printf '{"arm": "%s", "app_kib_without_site": %s, "executable_bytes": %s}\n' "$arm" \
    "$(( $(du -sk "$app" | cut -f1) - $(du -sk "$app/site" | cut -f1) ))" "$(wc -c < "$app/$(exe_of $arm)" | tr -d ' ')" >> "$OUT/apps.jsonl"
done

DEVICE=$(xcrun simctl create rn-shell "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$RUNTIME")
xcrun simctl boot "$DEVICE"
xcrun simctl bootstatus "$DEVICE" -b > /dev/null
bundle= exe=
docs() { echo "$(xcrun simctl get_app_container "$DEVICE" "$bundle" data)/Documents"; }

# Waits up to $2 seconds for Documents/$1.json and prints it, else the events so far as a timeout.
wait_for() {
  local f; f="$(docs)/$1.json"
  for _ in $(seq "$2"); do
    [[ -s $f ]] && { cat "$f"; return; }
    sleep 1
  done
  echo "{\"timeout\": $(cat "$(docs)/events.json" 2>/dev/null || echo null)}"
}

ask() { echo "$1" > "$(docs)/ask"; wait_for "step-$1" 40; }

# The UDP sockets the app's own process holds: a simulator's app is a process of the host, its web view's are others.
udp_owner() {
  { lsof -nP -a -c "$exe" -iUDP -Fpcn 2>/dev/null || true; } | python3 -I -c 'import json, sys
rows, p = [], {}
for l in sys.stdin.read().splitlines():
    if l[0] == "p": p = {"pid": l[1:]}
    elif l[0] == "c": p["command"] = l[1:]
    elif l[0] == "n": rows.append({**p, "name": l[1:]})
print(json.dumps(rows))'
}

row() {
  printf '{"arm": "%s", "runtime": "%s", "round": %s, "visit": "%s", "result": %s, "relay_log": %s}\n' "$1" "$RUNTIME" "$2" "$3" "$4" \
    "$(tail -40 "$(docs)/relay.log" 2>/dev/null | python3 -I -c 'import json, sys; print(json.dumps(sys.stdin.read().splitlines()))')" >> "$OUT/rows.jsonl"
  echo "$1 round $2 $3: $(head -c 240 <<<"$4")"
}

visit() {
  local arm=$1 round=$2 name=$3 result
  bundle=$(bundle_of $arm) exe=$(exe_of $arm)
  xcrun simctl uninstall "$DEVICE" "$bundle" 2>/dev/null || true
  xcrun simctl install "$DEVICE" "$(app_of $arm)"
  xcrun simctl launch --terminate-running-process "$DEVICE" "$bundle" --visit "$name" > /dev/null
  case $name in
    fill | cine) result=$(wait_for "$name" 420) ;;
    return)
      local before owner back
      before=$(wait_for return 240)
      owner=$(udp_owner)
      xcrun simctl launch "$DEVICE" com.apple.Preferences > /dev/null
      sleep 60
      xcrun simctl launch "$DEVICE" "$bundle" > /dev/null
      back=$(ask after)
      result=$(printf '{"before": %s, "udp_owner": %s, "after": %s}' "$before" "$owner" "$back") ;;
  esac
  xcrun simctl terminate "$DEVICE" "$bundle" 2>/dev/null || true
  [[ $name == return ]] && result=$(printf '{"visit": %s, "udp_owner_stopped": %s}' "$result" "$(udp_owner)")
  row "$arm" "$round" "$name" "$result"
  return 0
}

if [[ -n ${VISITS:-} ]]; then
  for v in $VISITS; do visit "${v%%:*}" 1 "${v#*:}"; done
  exit 0
fi
for round in $(seq "${ROUNDS:-2}"); do
  # Each visit's two arms back to back, the visits and the arms in an order seeded before the run.
  for v in $(python3 -I -c "import random, sys; r = random.Random(20261226 + int(sys.argv[1]))
print(*[f'{a}:{v}' for v in r.sample(sys.argv[2:], len(sys.argv) - 2) for a in r.sample(['plain', 'react-native'], 2)])" "$round" ${ROUND_VISITS:-fill cine return}); do
    visit "${v%%:*}" "$round" "${v#*:}"
  done
done
