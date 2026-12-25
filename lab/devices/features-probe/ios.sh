#!/usr/bin/env bash
# Builds the iOS shell probe with the features page, runs each iOS route's load and its relaunch on each simulator
# runtime, rounds in a seeded order: ios.sh RUNTIME...   (macOS with Xcode; aioquic importable by python3;
# probe-host.test in the hosts file at a non-loopback address of the Mac). Rows land in out/rows.jsonl.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
RUNTIMES=("$@")
OUT="${OUT:-$HERE/out}"
ROUNDS="${ROUNDS:-3}"
SEED=20261224
NET=https://probe-host.test:8443
BUNDLE=net.wtpacs.iosshellprobe
BUILD="$OUT/build"
mkdir -p "$BUILD"
: >"$OUT/rows.jsonl"

"$HERE/certs.sh" "$BUILD/certs"
"$HERE/page.sh" "$BUILD/page"
hash=$(python3 -I -c 'import sys, urllib.parse; print(urllib.parse.quote(sys.argv[1], safe=""))' "$(cat "$BUILD/certs/hash.txt")")

source "$HERE/ios-common.sh"
build_app

python3 -I "$HERE/serve.py" "$BUILD/page" "$BUILD/certs/leaf.pem" "$BUILD/certs/leaf.key" 8443 "$OUT/rows.jsonl" &
SERVE=$!
python3 "$HERE/wt_server.py" "$BUILD/certs/leaf.pem" "$BUILD/certs/leaf.key" 8444 >"$OUT/wt.log" 2>&1 &
WT=$!
DEVICES=()
trap 'kill $SERVE $WT; for d in "${DEVICES[@]:-}"; do xcrun simctl delete "$d" || true; done' EXIT

for runtime in "${RUNTIMES[@]}"; do DEVICES+=("$(boot_device "$runtime")"); done

url_of() {
  case $1 in
    I-app | I-app-fullscreen) echo "probe://app/features.html" ;;
    I-net | safari) echo "$NET/features.html" ;;
    iso-probe) echo "probe://app/iso/features.html" ;;
    iso-tauri) echo "tauri://localhost/iso/features.html" ;;
    iso-capacitor) echo "capacitor://localhost/iso/features.html" ;;
    iso-https) echo "$NET/iso/features.html" ;;
  esac
}

cases_of() {
  case $1 in
    iso-*) echo "&cases=none" ;;
    I-app-fullscreen) echo "&cases=fullscreen" ;;
  esac
}

run_route() {
  local device=$1 runtime=$2 route=$3 round=$4 token="$3-$2-$4" base
  base="$(url_of "$route")?route=$route/$runtime&round=$round&token=$token&report=$NET&wt=https://probe-host.test:8444/wt&hash=$hash$(cases_of "$route")"
  launch "$device" "$route" "$base&phase=write"
  echo "$route/$runtime round $round write: $(wait_row "$device" "$route" "$token" write)"
  [[ $route == iso-* || $route == I-app-fullscreen ]] && return
  sleep "${SETTLE_S:-30}"
  [[ $route == safari ]] || xcrun simctl terminate "$device" "$BUNDLE" || true
  launch "$device" "$route" "$base&phase=read"
  echo "$route/$runtime round $round read: $(wait_row "$device" "$route" "$token" read)"
}

ROUTES=(I-app I-app-fullscreen I-net safari iso-probe iso-tauri iso-capacitor iso-https)
for round in $(seq "$ROUNDS"); do
  order=$(seeded_order $((SEED + round)) "${ROUTES[@]}")
  for k in "${!RUNTIMES[@]}"; do
    for route in $order; do run_route "${DEVICES[$k]}" "${RUNTIMES[$k]}" "$route" "$round"; done
  done
done
