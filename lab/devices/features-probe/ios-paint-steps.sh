#!/usr/bin/env bash
# §13's steps on the product's viewer in WKWebView (I-app, I-net) and the simulator's Safari, loads in a seeded order:
#   ios-paint-steps.sh RUNTIME   (as ios-webtransport.sh; beats.sh applied to this checkout first)
# ROUTES, ARMS: a subset of each; PAINTS: the ways to paint each load takes (?paint=), none by default
#   (docs/client/evidence/safari-paint-three-ways.md §3).
# features-by-route/probe.md §Protocol 4. Rows land in out/held.jsonl, the server's log in out/server.log.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
RUNTIME=$1
OUT="${OUT:-$HERE/out}"
ROUNDS="${ROUNDS:-3}"
SEED=1224
ROUTES="${ROUTES:-I-app I-net safari}"
ARMS="${ARMS:-500ms after-restore}"
PAINTS="${PAINTS:--}"
FRAMES=80
NET=https://probe-host.test:8443
BUNDLE=net.wtpacs.iosshellprobe
BUILD="$OUT/build"
ROWS="$OUT/held.jsonl"
mkdir -p "$BUILD"
: >"$ROWS"
grep -q 'beat.js' "$REPO/client/view/view-worker.js" || { echo "beats.sh not applied"; exit 1; }

"$HERE/certs.sh" "$BUILD/certs"
hash=$(openssl x509 -in "$BUILD/certs/leaf.pem" -outform der | openssl dgst -sha256 -hex | sed 's/.*= //')

# The viewer's files where its absolute paths name them, paint-steps.js added to its page; §3's series of the Safari rounds.
P="$BUILD/page"
mkdir -p "$P/lab/redial-after-drop" "$P/lab/devices/features-probe" "$P/series" "$P/wt" "$BUILD/series/frames"
cp -R "$REPO/client" "$P/" && find "$P/client" -name node_modules -prune -exec rm -rf {} +
cp "$REPO/lab/redial-after-drop/beat.js" "$P/lab/redial-after-drop/"
cp "$HERE/paint-steps.js" "$P/lab/devices/features-probe/"
# ?paint= is a lab parameter: the page loads lab/viewer/levers.js and what it imports.
[[ $PAINTS == - ]] || cp -R "$REPO/lab/viewer" "$REPO/lab/frame-clock" "$P/lab/"
sed -i 's#</body>#<script type="module" src="/lab/devices/features-probe/paint-steps.js"></script></body>#' "$P/client/viewer/index.html"
grep -q paint-steps.js "$P/client/viewer/index.html"
digest="$(cat "$REPO/client/contract/frames/grey-16.xxh3")"
for i in $(seq -f %03g 0 $((FRAMES - 1))); do cp "$REPO/client/contract/frames/grey-16.j2c" "$BUILD/series/frames/$i.htj2k"; done
python3 -I - "$P/series/metadata" "$FRAMES" "$digest" <<'PY'
import json, sys
out, n, d = sys.argv[1], int(sys.argv[2]), sys.argv[3]
json.dump({"frameCount": n, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
           "window": {"center": [30000], "width": [60000], "function": "LINEAR"},
           "digests": {"algorithm": "xxh3-64", "frames": [d] * n}}, open(out, "w"))
PY
"$REPO/target/release/pack-series" --metadata "$P/series/metadata" --frames "$BUILD/series/frames" --output "$BUILD/series/series.sbnd"
echo "{\"wt_url\": \"https://probe-host.test:4433/\", \"cert_sha256\": \"$hash\", \"client\": \"ts\"}" >"$P/wt/dev-transport.json"

source "$HERE/ios-common.sh"
build_app

python3 -I "$HERE/serve.py" "$P" "$BUILD/certs/leaf.pem" "$BUILD/certs/leaf.key" 8443 "$ROWS" &
PIDS=($!)
# `ask written`: each ask the server serves, on its clock (held_summary.py reads them).
RUST_LOG=series_server::transport::link=debug "$REPO/target/release/series-server" --port 4433 --bind 0.0.0.0 \
  --series "$BUILD/series/series.sbnd" --cert-pem "$BUILD/certs/leaf.pem" --key-pem "$BUILD/certs/leaf.key" \
  --allow-origin probe://app --allow-origin "$NET" >"$OUT/server.log" 2>&1 &
PIDS+=($!)
DEVICE=
trap 'kill "${PIDS[@]}"; [[ -z $DEVICE ]] || xcrun simctl delete "$DEVICE" || true' EXIT

DEVICE=$(boot_device "$RUNTIME")
root=$(xcrun simctl list runtimes -j | python3 -I -c 'import json, sys; r = sys.argv[1]
print(next(x["runtimeRoot"] for x in json.load(sys.stdin)["runtimes"] if x["identifier"].endswith(r)))' "$RUNTIME")
for plist in System/Library/Frameworks/WebKit.framework/Info.plist Applications/MobileSafari.app/Info.plist; do
  echo "$plist $(plutil -extract CFBundleVersion raw "$root/$plist" 2>&1)"
done | tee "$OUT/versions.txt"

url_of() {
  case $1 in
    I-app) echo "probe://app/client/viewer/index.html" ;;
    I-net | safari) echo "$NET/client/viewer/index.html" ;;
  esac
}

# Each origin's storage, the viewer's cached frames among it, removed before every load: each round asks the server.
clear_storage() {
  xcrun simctl terminate "$DEVICE" "$BUNDLE" 2>/dev/null || true
  xcrun simctl terminate "$DEVICE" com.apple.mobilesafari 2>/dev/null || true
  sleep 2
  echo "$1 $(find "$HOME/Library/Developer/CoreSimulator/Devices/$DEVICE/data" -type d -path '*/WebsiteData/*' \( -name Default -o -name Origins \) \
    -prune -print -exec rm -rf {} + 2>/dev/null | tr '\n' ' ')" >>"$OUT/cleared.log"
}

LOADS=()
for route in $ROUTES; do for arm in $ARMS; do for way in $PAINTS; do LOADS+=("$route:$arm:$way"); done; done; done
order=0
for round in $(seq "$ROUNDS"); do
  for load in $(seeded_order $((SEED + round)) "${LOADS[@]}"); do
    IFS=: read -r route arm way <<<"$load"
    token="$route-$arm-$round" paint=
    [[ $way == - ]] || token="$route-$arm-$way-$round" paint="&paint=$way"
    clear_storage "$token"
    launch "$DEVICE" "$route" "$(url_of "$route")?preset=on-demand&telemetry=1&steps=$arm$paint&order=$order&round=$round&route=$route&token=$token&report=$NET&frames=$FRAMES"
    echo "$token: $(ROWS=$ROWS WAIT_S=300 wait_row "$DEVICE" "$route" "$token" steps)"
    xcrun simctl io "$DEVICE" screenshot "$OUT/held-$order-$token.png" >/dev/null 2>&1 || true
    order=$((order + 1))
  done
done
