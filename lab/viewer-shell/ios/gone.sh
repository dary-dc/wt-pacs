#!/usr/bin/env bash
# The page's process ended, each cause in turn, on one simulator runtime: docs/app/evidence/route-a-process-gone.md.
#   lab/viewer-shell/ios/gone.sh SERIES.sbnd METADATA.json RUNTIME   as run.sh: macOS with Xcode, the host's side built,
#   OPENSSL=; RECOVER=none the handler removed. A row a cause to OUT/gone.jsonl; screenshots to OUT/shots/.
# The simulator's processes are the Mac's own, so the Mac ends them; sudo for memory_pressure.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2 RUNTIME=$3
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-3}"
RECOVER="${RECOVER:-on}"
BUNDLE=net.wtpacs.viewershell
PAGE="/client/viewer/index.html"
mkdir -p "$OUT/shots"

source "$HERE/../serve.sh"
DEVICE=
trap 'kill "${SERVED[@]}" 2>/dev/null || true; [[ -n $DEVICE ]] && xcrun simctl delete "$DEVICE" || true' EXIT
serve "$SBND" "$METADATA" "$OUT/host-$RUNTIME-$RECOVER"

app="$OUT/build/Shell.app"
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
xcrun --sdk iphonesimulator swiftc -O -parse-as-library -target "$(uname -m)-apple-ios17.0-simulator" "$HERE/Shell.swift" "$HERE/Channels.swift" \
  -o "$app/Shell"
cp -R "$SITE" "$app/site"
cp "$HERE/../drive.js" "$app/"
codesign --force --sign - "$app"

DEVICE=$(xcrun simctl create "gone-$RUNTIME" "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$RUNTIME")
xcrun simctl boot "$DEVICE"
xcrun simctl bootstatus "$DEVICE" -b >/dev/null

file() { cat "$(xcrun simctl get_app_container "$DEVICE" "$BUNDLE" data)/Documents/$1.json" 2>/dev/null || true; }

wait_for() {
  local got
  for _ in $(seq "$2"); do
    got=$(file "$1")
    if [[ $got == '{'* ]]; then echo "$got"; return; fi
    sleep 1
  done
  echo '"timeout"'
}

ms() { python3 -I -c 'import time; print(int(time.time() * 1000))'; }
# The simulator runtime's own WebKit, not the Mac's.
pages() { pgrep -f 'simruntime.*com.apple.WebKit.WebContent' | tr '\n' ' ' | sed 's/ $//' || true; }
app_pid() { pgrep -f 'Shell.app/Shell' | tr '\n' ' ' | sed 's/ $//' || true; }
shot() { xcrun simctl io "$DEVICE" screenshot "$OUT/shots/ios-$RUNTIME-$RECOVER-$1.png" >/dev/null 2>&1 || true; }
json() { python3 -I -c 'import json, sys; print(json.dumps(sys.argv[1]))' "$1"; }
start() { xcrun simctl launch $1 "$DEVICE" "$BUNDLE" --page "$PAGE" --visit gone --recover "$RECOVER" >/dev/null; }

row() {
  local round=$1 cause=$2 how=$3 t0=$4 pages0=$5 app0=$6 result=$7
  printf '{"system": "ios", "runtime": "%s", "link": "ws", "recover": "%s", "round": %s, "cause": "%s", "how": %s, "at": %s, "end": %s, "renderers": {"before": %s, "after": %s}, "app": {"before": %s, "after": %s}, "slice": %s, "result": %s}\n' \
    "$RUNTIME" "$RECOVER" "$round" "$cause" "$(json "$how")" "$t0" "$(ms)" "$(json "$pages0")" "$(json "$(pages)")" \
    "$(json "$app0")" "$(json "$(app_pid)")" "$(file slice | grep '^{' || echo null)" "$result" >>"$OUT/gone.jsonl"
  echo "$RUNTIME $RECOVER round $round $cause: $(head -c 240 <<<"$result")"
}

forced() {
  local round=$1 cause=$2 how=$3 p0 a0 t0
  rm -f "$(xcrun simctl get_app_container "$DEVICE" "$BUNDLE" data)/Documents/recovered.json"
  p0=$(pages) a0=$(app_pid) t0=$(ms)
  eval "$how" || echo "forcing $cause failed: $how"
  if [[ $RECOVER == none ]]; then
    sleep 15
    shot "$round-$cause"
    row "$round" "$cause" "$how" "$t0" "$p0" "$a0" '{"recovered": "not asked: no handler"}'
    return
  fi
  row "$round" "$cause" "$how" "$t0" "$p0" "$a0" "$(wait_for recovered 150)"
  shot "$round-$cause"
}

for round in $(seq "$ROUNDS"); do
  xcrun simctl uninstall "$DEVICE" "$BUNDLE" || true
  xcrun simctl install "$DEVICE" "$app"
  start --terminate-running-process
  first=$(wait_for first 240)
  echo "round $round first: $(head -c 200 <<<"$first")"
  # In the fill, a crash (SIGSEGV); at rest, a kill (SIGKILL), as jetsam ends a process.
  forced "$round" fill 'kill -SEGV $(pages)'
  [[ $RECOVER == none ]] && { xcrun simctl terminate "$DEVICE" "$BUNDLE" || true; continue; }
  sleep 20
  forced "$round" rest 'kill -KILL $(pages)'
  p0=$(pages) a0=$(app_pid) t0=$(ms)
  sudo timeout 20 memory_pressure -S -l critical >/dev/null 2>&1 || true
  sudo timeout 10 memory_pressure -S -l normal >/dev/null 2>&1 || true
  xcrun simctl spawn "$DEVICE" notifyutil -p com.apple.system.lowmemory || true
  sleep 10
  row "$round" memory "memory_pressure -S -l critical on the Mac; notifyutil -p com.apple.system.lowmemory in the simulator" \
    "$t0" "$p0" "$a0" '{"read": "the slice row: the page answering, the events"}'
  xcrun simctl launch "$DEVICE" com.apple.Preferences >/dev/null
  sleep 3
  forced "$round" app 'kill -KILL $(app_pid); sleep 3; start'
  xcrun simctl terminate "$DEVICE" "$BUNDLE" || true
done
