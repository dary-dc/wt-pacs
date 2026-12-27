#!/usr/bin/env bash
# The trial's rounds on one simulator, each round's files in OUT/<round>/: docs/app/evidence/react-native-runs-the-page.md §10.
#   ios/run.sh SERIES.sbnd METADATA.json    macOS with Xcode and CocoaPods; series-server built; the native libraries in
#   core/native/ios/; npm ci and nitrogen done; OPENSSL= an OpenSSL 3
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../../.." && pwd)"
SBND=$1 METADATA=$2
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-2}"
BUNDLE=net.wtpacs.rnpage
DEVICE=

source "$ROOT/lab/rn-app/serve.sh"
trap 'kill "$SERVED" 2>/dev/null || true; [[ -z $DEVICE ]] || xcrun simctl delete "$DEVICE" || true' EXIT
serve "$SBND" "$METADATA" "$OUT/host" 127.0.0.1

(cd "$HERE" && pod install >"$OUT/pod-install.log" 2>&1) || { tail -40 "$OUT/pod-install.log"; exit 1; }
xcodebuild -workspace "$HERE/RnPage.xcworkspace" -scheme RnPage -configuration Release -sdk iphonesimulator -arch arm64 \
  -derivedDataPath "$HERE/build" CODE_SIGNING_ALLOWED=NO build >"$OUT/xcodebuild.log" 2>&1 || { grep -E 'error:' "$OUT/xcodebuild.log" | head -40; tail -40 "$OUT/xcodebuild.log"; exit 1; }
APP="$HERE/build/Build/Products/Release-iphonesimulator/RnPage.app"
find "$APP" -type f | sed "s|$APP/||" | sort >"$OUT/app-files.txt"
otool -L "$APP/RnPage" >"$OUT/app-links.txt" || true

read -r RUNTIME TYPE < <(xcrun simctl list runtimes -j | python3 -c 'import json,sys
r=[x for x in json.load(sys.stdin)["runtimes"] if x["platform"]=="iOS" and x["isAvailable"]][-1]
print(r["identifier"], [d["identifier"] for d in r["supportedDeviceTypes"] if d["name"].startswith("iPhone")][-1])')
DEVICE=$(xcrun simctl create rn-page "$TYPE" "$RUNTIME")
echo "$RUNTIME $TYPE" >"$OUT/device.txt"
xcrun simctl boot "$DEVICE"
xcrun simctl bootstatus "$DEVICE" -b >/dev/null

# C2: quinn's socket is unconnected, so its far end is not listed: the UDP sockets process PID holds, by local port,
# to be matched with the source port of the packets the loopback carried to the server.
sockets() {
  { lsof -nP -a -p "$1" -iUDP 2>/dev/null || true; } | awk -v who="$2" -v pid="$1" '
    NR > 1 { n = split($9, a, ":"); printf "{\"who\":\"%s\",\"pid\":%s,\"command\":\"%s\",\"name\":\"%s\",\"port\":%s}\n", who, pid, $1, $9, a[n] }'
  echo "{\"who\":\"$2\",\"pid\":${1:-null}}"
}

round() {
  local round=$1 dir="$OUT/$1" docs pid start
  mkdir -p "$dir"
  start="$(mktemp)"
  xcrun simctl uninstall "$DEVICE" "$BUNDLE" || true
  xcrun simctl install "$DEVICE" "$APP"
  sudo timeout 900 tcpdump -i lo0 -n -l -c 20 udp dst port "$SERVER_PORT" >"$dir/packets.txt" 2>"$dir/tcpdump.log" &
  sleep 2
  pid=$(xcrun simctl launch "$DEVICE" "$BUNDLE" | awk '{print $NF}')
  docs="$(xcrun simctl get_app_container "$DEVICE" "$BUNDLE" data)/Documents"
  for _ in $(seq 600); do [[ -e "$docs/hold.json" ]] || ! kill -0 "$pid" 2>/dev/null && break; sleep 1; done
  if [[ -e "$docs/hold.json" ]]; then
    { sockets "$pid" app; sockets "$(pgrep -x SpringBoard | head -1 || true)" mutant-springboard; } >"$dir/sockets.jsonl"
    ps -o pid,comm -p "$pid" >"$dir/process.txt" || true
  else
    echo "no hold.json within 600 s" >>"$dir/timeout.txt"
  fi
  for _ in $(seq 1500); do [[ -e "$docs/done.json" ]] || ! kill -0 "$pid" 2>/dev/null && break; sleep 1; done
  [[ -e "$docs/done.json" ]] || echo "no done.json within 1500 s" >>"$dir/timeout.txt"
  xcrun simctl io "$DEVICE" screenshot "$dir/screen.png" >/dev/null 2>&1 || true
  cp "$docs"/*.json "$dir/" 2>/dev/null || true
  xcrun simctl spawn "$DEVICE" log show --last 30m --predicate 'process == "RnPage"' --style compact >"$dir/log.txt" 2>&1 || true
  find "$HOME/Library/Logs/DiagnosticReports" -name 'RnPage*' -newer "$start" -exec cp {} "$dir/" \; 2>/dev/null || true
  xcrun simctl terminate "$DEVICE" "$BUNDLE" || true
  echo "round $round: $(ls "$dir" | tr '\n' ' ')"
}

for r in $(seq "$ROUNDS"); do round "$r"; done
