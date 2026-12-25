#!/usr/bin/env bash
# The engine case with and without the web view's Lockdown Mode, on one iOS runtime, loads in a seeded order:
#   ios-lockdown.sh RUNTIME   (as ios.sh). features-by-route/probe.md §Protocol 3. Rows land in out/lockdown.jsonl.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
RUNTIME=$1
OUT="${OUT:-$HERE/out}"
ROUNDS="${ROUNDS:-3}"
SEED=20261226
NET=https://probe-host.test:8443
BUNDLE=net.wtpacs.iosshellprobe
BUILD="$OUT/lockdown-build"
mkdir -p "$BUILD"
: >"$OUT/lockdown.jsonl"

"$HERE/certs.sh" "$BUILD/certs"
"$HERE/page.sh" "$BUILD/page"
source "$HERE/ios-common.sh"
build_app

python3 -I "$HERE/serve.py" "$BUILD/page" "$BUILD/certs/leaf.pem" "$BUILD/certs/leaf.key" 8443 "$OUT/lockdown.jsonl" &
SERVE=$!
DEVICE=
trap 'kill $SERVE; [[ -z $DEVICE ]] || xcrun simctl delete "$DEVICE" || true' EXIT
DEVICE=$(boot_device "$RUNTIME")

ROUTES=(I-app I-app-lockdown I-net I-net-lockdown safari)
for round in $(seq "$ROUNDS"); do
  for route in $(seeded_order $((SEED + round)) "${ROUTES[@]}"); do
    case $route in I-app*) page=probe://app/features.html ;; *) page=$NET/features.html ;; esac
    token="$route-$RUNTIME-$round"
    launch "$DEVICE" "$route" "$page?route=$route/$RUNTIME&round=$round&token=$token&report=$NET&phase=write&cases=engine"
    echo "$token: $(ROWS="$OUT/lockdown.jsonl" wait_row "$DEVICE" "$route" "$token" write)"
  done
done
