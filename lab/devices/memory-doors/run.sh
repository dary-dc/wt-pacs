#!/usr/bin/env bash
# Builds the doors app and runs it once on each simulator runtime, then its two mutants on the first: run.sh RUNTIME...
# (macOS with Xcode). Rows land in $OUT/rows.jsonl, one JSON object a line.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="${OUT:-$HERE/out}"
ROUNDS="${ROUNDS:-5}"
SEED=20261225
BUNDLE=net.wtpacs.memorydoors
APP="$OUT/build/Doors.app"
mkdir -p "$APP"
: >"$OUT/rows.jsonl"
limit() { perl -e 'alarm shift; exec @ARGV' "$@"; }
say() { echo "$(date -u +%T) $*" | tee -a "$OUT/progress.txt"; }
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

DEVICES=()
trap 'for d in "${DEVICES[@]:-}"; do limit 60 xcrun simctl delete "$d" || true; done' EXIT

visit() {
  local device=$1 runtime=$2 mutant=$3 rounds=$4 data
  data="$(limit 60 xcrun simctl get_app_container "$device" "$BUNDLE" data)/Documents"
  rm -f "$data/done" "$data/rows.jsonl"
  say "$runtime ${mutant:-counted}: launch, the app's data at ${data#"$HOME"}"
  limit 300 xcrun simctl launch --terminate-running-process --stdout="$OUT/$runtime-$mutant-stdout.txt" \
    --stderr="$OUT/$runtime-$mutant-stderr.txt" "$device" "$BUNDLE" \
    --runtime "$runtime" --rounds "$rounds" --seed "$SEED" --mutant "$mutant" >/dev/null || say "launch exited $?"
  for _ in $(seq "${WAIT_S:-300}"); do [[ -e $data/done ]] && break; sleep 1; done
  [[ -e $data/done ]] || {
    echo "{\"door\":\"timeout\",\"runtime\":\"$runtime\",\"mutant\":\"$mutant\"}" >>"$OUT/rows.jsonl"
    limit 60 xcrun simctl io "$device" screenshot "$OUT/$runtime-$mutant-timeout.png" >/dev/null 2>&1 || true
    cp ~/Library/Logs/DiagnosticReports/Doors* "$OUT/" 2>/dev/null || say "no crash report"
  }
  cat "$data/rows.jsonl" >>"$OUT/rows.jsonl" 2>/dev/null || true
  say "$runtime ${mutant:-counted}: $(wc -l <"$data/rows.jsonl" 2>/dev/null || echo 0) rows"
}

for runtime in "$@"; do
  say "$runtime: create, boot, install"
  d=$(limit 120 xcrun simctl create "doors-$runtime" "iPhone 17" "com.apple.CoreSimulator.SimRuntime.$runtime")
  DEVICES+=("$d")
  { limit 900 xcrun simctl boot "$d"; limit 900 xcrun simctl bootstatus "$d" -b >/dev/null; limit 900 xcrun simctl install "$d" "$APP"; } >&2
  visit "$d" "$runtime" "" "$ROUNDS"
done
for mutant in native page; do visit "${DEVICES[0]}" "$1" "$mutant" 1; done
