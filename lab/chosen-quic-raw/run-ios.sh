#!/usr/bin/env bash
# Every visit of docs/app/evidence/chosen-quic-raw.md on one simulator, each visit's files in OUT/<round>-<arm>/:
# the five probes of the first stream, then ROUNDS rounds of fill, asks and wrong-cert, on the group and on
# NetworkConnection, in SEED's order.
#   lab/chosen-quic-raw/run-ios.sh SERIES.sbnd RUNTIME APP    series-server built; OPENSSL= an OpenSSL 3
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
SBND=$1 RUNTIME=$2 APP=$3
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-3}" SEED="${SEED:-20261226}"
BUNDLE=net.wtpacs.chosenquicraw
DEVICE=

source "$HERE/serve.sh"
trap 'kill ${SERVED[@]+"${SERVED[@]}"} 2>/dev/null || true; rm -f "$OUT"/host/*-key.pem; [[ -z $DEVICE ]] || xcrun simctl delete "$DEVICE" || true' EXIT
serve "$SBND" "$OUT" 127.0.0.1 "$SEED"

DEVICE=$(xcrun simctl create chosen-quic-raw "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$RUNTIME")
xcrun simctl boot "$DEVICE"
xcrun simctl bootstatus "$DEVICE" -b >/dev/null

visit() {
  local name=$1 arm=${1#*-} dir="$OUT/$1" docs
  mkdir -p "$dir"
  xcrun simctl uninstall "$DEVICE" "$BUNDLE" || true
  xcrun simctl install "$DEVICE" "$APP"
  docs="$(xcrun simctl get_app_container "$DEVICE" "$BUNDLE" data)/Documents"
  mkdir -p "$docs" && cp "$OUT/visit.json" "$docs/"
  echo "$name" >>"$OUT/order.txt"
  xcrun simctl launch "$DEVICE" "$BUNDLE" -visit "$arm" >/dev/null
  for _ in $(seq 600); do [[ -e "$docs/done-$arm.json" ]] && break; sleep 1; done
  [[ -e "$docs/done-$arm.json" ]] || echo "no done-$arm.json within 600 s" >"$dir/timeout.txt"
  [[ -e "$docs/$arm.json" ]] && cp "$docs/$arm.json" "$dir/"
  xcrun simctl spawn "$DEVICE" log show --last 10m --style compact --predicate 'process == "ChosenQuicRaw"' >"$dir/log.txt" 2>&1 || true
  xcrun simctl terminate "$DEVICE" "$BUNDLE" || true
  echo "$name: $(head -c 300 "$dir/$arm.json" 2>/dev/null || echo none)"
}

for way in plain group-send before-start extract-before-start plain-then-group; do visit "0-probe-$way"; done
for name in $(visits "$SEED" "$ROUNDS" fill asks wrong-cert connection-fill connection-asks connection-wrong-cert); do visit "$name"; done
