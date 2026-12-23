#!/usr/bin/env bash
# Every visit of docs/native/evidence/viewer-in-app-shell.md on each simulator runtime, rows to OUT/rows.jsonl.
#   lab/viewer-shell/ios/run.sh SERIES.sbnd METADATA.json RUNTIME...   macOS with Xcode; series-server, loopback-relay and
#   client/transport/ts/dist/{ws,app}-session.js built; OPENSSL= an OpenSSL 3 (LibreSSL lacks -addext on older macOS);
#   LINK= ws (default) or scheme, the page's link to the frames: docs/native/evidence/viewer-without-socket.md; own, the
#   page dialling the server itself, both arms of docs/native/evidence/viewer-over-its-own-webtransport.md
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2
shift 2
RUNTIMES=("$@")
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-3}"
LINK="${LINK:-ws}"
BUNDLE=net.wtpacs.viewershell
# The page kept open after its check, so the cache's trailing writes land (client/transport/cache.js `write`).
LINGER=15
mkdir -p "$OUT"
: >"$OUT/rows.jsonl"

source "$HERE/../serve.sh"
DEVICES=()
trap 'kill "${SERVED[@]}" 2>/dev/null || true; for d in "${DEVICES[@]:-}"; do [[ -n $d ]] && xcrun simctl delete "$d" || true; done' EXIT
if [[ $LINK == own ]]; then serve_own "$SBND" "$METADATA" "$OUT/host" 127.0.0.1 viewer://app; else serve "$SBND" "$METADATA" "$OUT/host"; fi
ARM=$LINK QUERY=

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
xcrun --sdk iphonesimulator swiftc -O -parse-as-library -target "$(uname -m)-apple-ios17.0-simulator" "$HERE/Shell.swift" -o "$app/Shell"
cp -R "$SITE" "$app/site"
cp "$HERE/../drive.js" "$app/"
codesign --force --sign - "$app"

for runtime in "${RUNTIMES[@]}"; do
  d=$(xcrun simctl create "shell-$runtime" "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$runtime")
  DEVICES+=("$d")
  xcrun simctl boot "$d"
  xcrun simctl bootstatus "$d" -b >/dev/null
  [[ $LINK != own ]] || xcrun simctl keychain "$d" add-root-cert "$ROOT_PEM"
done

fresh() { xcrun simctl uninstall "$1" "$BUNDLE" || true; xcrun simctl install "$1" "$app"; }

# Waits up to $3 seconds for the app's Documents/$2.json and prints it, or "timeout".
wait_for() {
  local file="$(xcrun simctl get_app_container "$1" "$BUNDLE" data)/Documents/$2.json"
  for _ in $(seq "$3"); do
    if [[ -s $file ]]; then cat "$file"; return; fi
    sleep 1
  done
  echo '"timeout"'
}

# One visit: check (the page's own check) or return (drive.js's steps, the app sent away and brought back between them).
visit() {
  local d=$1 runtime=$2 round=$3 name=$4 kind=$5 page=$6$QUERY result start=$(date +%s)
  # The last visit's files go before the launch: the app's own removal can come after wait_for's first read.
  rm -f "$(xcrun simctl get_app_container "$d" "$BUNDLE" data)"/Documents/{check,before,return}.json
  xcrun simctl launch --terminate-running-process "$d" "$BUNDLE" --page "$page" --visit "$kind" >/dev/null
  if [[ $kind == check ]]; then
    result=$(wait_for "$d" check 420)
    sleep "$LINGER"
  else
    local before away
    before=$(wait_for "$d" before 240)
    xcrun simctl launch "$d" com.apple.Preferences >/dev/null
    sleep 15
    away=$(xcrun simctl launch "$d" "$BUNDLE" 2>&1 || true)
    result=$(printf '{"before": %s, "relaunch": %s, "return": %s}' "$before" "$(python3 -I -c 'import json,sys; print(json.dumps(sys.argv[1]))' "$away")" "$(wait_for "$d" return 60)")
  fi
  xcrun simctl terminate "$d" "$BUNDLE" || true
  printf '{"system": "ios", "runtime": "%s", "link": "%s", "round": %s, "visit": "%s", "start": %s, "end": %s, "result": %s}\n' \
    "$runtime" "$ARM" "$round" "$name" "$start" "$(date +%s)" "$result" >>"$OUT/rows.jsonl"
  echo "$runtime round $round $name: $(head -c 200 <<<"$result")"
}

CHECK="/client/viewer/index.html?check=1&deadline=300"
for round in $(seq "$ROUNDS"); do
  for arm in $([[ $LINK == own ]] && own_arms "$round" || echo "$LINK"); do
    [[ $LINK != own ]] || ARM="own-$arm" QUERY=$(own_query "$arm" 127.0.0.1)
    for k in "${!RUNTIMES[@]}"; do
      d=${DEVICES[$k]} r=${RUNTIMES[$k]}
      fresh "$d"
      visit "$d" "$r" "$round" first check "$CHECK"
      visit "$d" "$r" "$round" again check "$CHECK"
      fresh "$d"
      visit "$d" "$r" "$round" return return "/client/viewer/index.html?fill=0"
    done
  done
done
python3 -I "$HERE/../verdict.py" "$OUT/rows.jsonl"
