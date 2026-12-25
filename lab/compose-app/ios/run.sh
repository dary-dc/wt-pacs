#!/usr/bin/env bash
# The plain visits of docs/native/evidence/compose-app.md on one simulator, each visit's files in OUT/<round>-plain/.
#   lab/compose-app/ios/run.sh SERIES.sbnd METADATA.json RUNTIME APP    series-server built; OPENSSL= an OpenSSL 3;
#     BUNDLE= and PROCESS= for another app (lab/swift-app)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2 RUNTIME=$3 APP=$4
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-2}"
BUNDLE="${BUNDLE:-net.wtpacs.composeapp}" PROCESS="${PROCESS:-ComposeAppIos}"
DEVICE=

source "$HERE/../serve.sh"
trap 'kill "$SERVED" 2>/dev/null || true; [[ -z $DEVICE ]] || xcrun simctl delete "$DEVICE" || true' EXIT
serve "$SBND" "$METADATA" "$OUT" 127.0.0.1

DEVICE=$(xcrun simctl create compose-app "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$RUNTIME")
xcrun simctl boot "$DEVICE"
xcrun simctl bootstatus "$DEVICE" -b >/dev/null

visit() {
  local round=$1 kind=$2 dir="$OUT/$1-$2" docs
  mkdir -p "$dir"
  xcrun simctl uninstall "$DEVICE" "$BUNDLE" || true
  xcrun simctl install "$DEVICE" "$APP"
  docs="$(xcrun simctl get_app_container "$DEVICE" "$BUNDLE" data)/Documents"
  mkdir -p "$docs" && cp "$OUT/visit.json" "$docs/"
  xcrun simctl launch "$DEVICE" "$BUNDLE" -visit "$kind" >/dev/null
  for _ in $(seq 900); do [[ -e "$docs/done-$kind.json" ]] && break; sleep 1; done
  [[ -e "$docs/done-$kind.json" ]] || echo "no done-$kind.json within 900 s" >"$dir/timeout.txt"
  xcrun simctl io "$DEVICE" screenshot "$dir/screen.png" >/dev/null 2>&1 || true
  for f in "$kind.json" first.rgba first.samples jump.rgba jump.samples scroll.rgba scroll.samples; do
    [[ -e "$docs/$f" ]] && cp "$docs/$f" "$dir/"
  done
  xcrun simctl spawn "$DEVICE" log show --last 15m --style compact --predicate "process == \"$PROCESS\"" >"$dir/log.txt" 2>&1 || true
  xcrun simctl terminate "$DEVICE" "$BUNDLE" || true
  echo "round $round $kind: $(head -c 300 "$dir/$kind.json" 2>/dev/null || echo none)"
}

for round in $(seq "$ROUNDS"); do
  visit "$round" plain
done
