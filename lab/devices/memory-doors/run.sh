#!/usr/bin/env bash
# Builds the doors app and runs it once on each simulator runtime, then its three mutants on the first: run.sh RUNTIME...
# (macOS with Xcode). Rows land in $OUT/rows.jsonl, one JSON object a line.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="${OUT:-$HERE/out}"
ROUNDS="${ROUNDS:-5}"
DEVICE="${DEVICE:-iPhone 17}"
SEED=20261225
BUNDLE=net.wtpacs.memorydoors
APP="$OUT/build/Doors.app"
mkdir -p "$APP"
: >"$OUT/rows.jsonl"
limit() { perl -e 'alarm shift; exec @ARGV' "$@"; }
say() { echo "$(date -u +%T) $*" | tee -a "$OUT/progress.txt" >&2; }
timed() {
  local label=$1 seconds=$2 t0=$SECONDS code=0
  shift 2
  limit "$seconds" "$@" || code=$?
  say "$label: exit $code after $((SECONDS - t0)) s"
  return $code
}
say build

python3 -I - "$APP/Info.plist" "$BUNDLE" <<'PY'
import plistlib, sys
path, bundle = sys.argv[1:]
plistlib.dump({"CFBundleIdentifier": bundle, "CFBundleExecutable": "Doors", "CFBundleName": "Doors",
               "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.0", "CFBundleVersion": "1",
               "CFBundleSupportedPlatforms": ["iPhoneSimulator"], "MinimumOSVersion": "18.4", "UIDeviceFamily": [1],
               "LSRequiresIPhoneOS": True, "UILaunchScreen": {},
               "UIApplicationSceneManifest": {"UIApplicationSupportsMultipleScenes": False, "UISceneConfigurations": {
                   "UIWindowSceneSessionRoleApplication": [{"UISceneDelegateClassName": "SceneDelegate"}]}}},
              open(path, "wb"))
PY
limit 900 xcrun --sdk iphonesimulator swiftc -O -parse-as-library -target "$(uname -m)-apple-ios18.4-simulator" \
  "$HERE/Doors.swift" -o "$APP/Doors"
cp -R "$HERE/page" "$APP/page"
python3 -I "$HERE/strings_wasm.py" "$APP/page/strings.wasm"
codesign --force --sign - "$APP"

DEVICES=() DATA=()
trap 'for d in "${DEVICES[@]:-}"; do limit 60 xcrun simctl delete "$d" || true; done' EXIT

visit() {
  local device=$1 runtime=$2 mutant=$3 rounds=$4 data=$5
  rm -f "$data/done" "$data/rows.jsonl"
  say "$runtime ${mutant:-counted}: launch, the app's data at ${data#"$HOME"}"
  for _ in 1 2 3; do
    timed launch 300 xcrun simctl launch --terminate-running-process "$device" "$BUNDLE" \
      --runtime "$runtime" --rounds "$rounds" --seed "$SEED" --mutant "$mutant" >/dev/null && break
    sleep 10
  done
  for _ in $(seq "${WAIT_S:-300}"); do [[ -e $data/done ]] && break; sleep 1; done
  [[ -e $data/done ]] || {
    echo "{\"door\":\"timeout\",\"runtime\":\"$runtime\",\"mutant\":\"$mutant\"}" >>"$OUT/rows.jsonl"
    limit 60 xcrun simctl io "$device" screenshot "$OUT/$runtime-$mutant-timeout.png" >/dev/null 2>&1 || true
    cp ~/Library/Logs/DiagnosticReports/Doors* "$OUT/" 2>/dev/null || say "no crash report"
    limit 180 xcrun simctl spawn "$device" log show --last 20m --style compact \
      --predicate 'process == "Doors" OR subsystem == "com.apple.WebKit"' >"$OUT/$runtime-$mutant-log.txt" 2>&1 || true
  }
  cat "$data/rows.jsonl" >>"$OUT/rows.jsonl" 2>/dev/null || true
  say "$runtime ${mutant:-counted}: $(wc -l <"$data/rows.jsonl" 2>/dev/null || echo 0) rows"
}

for runtime in "$@"; do
  say "$runtime: create, boot, install"
  d=$(limit 120 xcrun simctl create "doors-$runtime" "$DEVICE" "com.apple.CoreSimulator.SimRuntime.$runtime")
  root=$(xcrun simctl list runtimes -j | python3 -I -c 'import json, sys
print(next(x["runtimeRoot"] for x in json.load(sys.stdin)["runtimes"] if x["identifier"].endswith(sys.argv[1])))' "$runtime")
  echo "$runtime $DEVICE WebKit $(plutil -extract CFBundleVersion raw "$root/System/Library/Frameworks/WebKit.framework/Info.plist" 2>&1)" \
    | tee -a "$OUT/webkit.txt"
  DEVICES+=("$d")
  timed boot 900 xcrun simctl boot "$d" >&2 || true
  timed bootstatus 1200 xcrun simctl bootstatus "$d" -b >/dev/null || true
  timed install 900 xcrun simctl install "$d" "$APP" >&2 || true
  data=""
  for _ in 1 2 3; do
    data="$(timed container 300 xcrun simctl get_app_container "$d" "$BUNDLE" data)" && break
  done
  [[ -n $data ]] || { say "$runtime: no data container"; continue; }
  DATA+=("$data/Documents")
  visit "$d" "$runtime" "" "$ROUNDS" "$data/Documents"
done
[[ -n ${DATA[0]:-} ]] && for mutant in native page stale; do visit "${DEVICES[0]}" "$1" "$mutant" 1 "${DATA[0]}"; done
