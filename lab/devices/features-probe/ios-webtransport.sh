#!/usr/bin/env bash
# The page's WebTransport in WKWebView against four servers on one iOS runtime, loads in a seeded order:
#   ios-webtransport.sh RUNTIME   (as ios.sh, and series-server and pack-series built in target/release)
# features-by-route/probe.md §Protocol 2. Rows land in out/rows.jsonl, the servers' logs in out/.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
RUNTIME=$1
OUT="${OUT:-$HERE/out}"
ROUNDS="${ROUNDS:-3}"
SEED=20261225
FRAMES=32
NET=https://probe-host.test:8443
BUNDLE=net.wtpacs.iosshellprobe
BUILD="$OUT/build"
mkdir -p "$BUILD"
: >"$OUT/rows.jsonl"

"$HERE/certs.sh" "$BUILD/certs"
"$HERE/page.sh" "$BUILD/page"
hash=$(python3 -I -c 'import sys, urllib.parse; print(urllib.parse.quote(sys.argv[1], safe=""))' "$(cat "$BUILD/certs/hash.txt")")

python3 -I - "$BUILD/series" "$BUILD/page/series-hashes.json" "$FRAMES" <<'PY'
import hashlib, json, sys
from pathlib import Path
run, hashes_path, count = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
(run / "frames").mkdir(parents=True, exist_ok=True)
hashes = []
for i in range(count):
    data = hashlib.shake_256(f"features-probe/{i}".encode()).digest(1 << 20)
    (run / "frames" / f"{i:03}.htj2k").write_bytes(data)
    hashes.append(hashlib.sha256(data).hexdigest())
(run / "metadata.json").write_text(json.dumps({"frameCount": count, "seriesLabel": "features-probe"}))
hashes_path.write_text(json.dumps(hashes))
PY
"$REPO/target/release/pack-series" --metadata "$BUILD/series/metadata.json" --frames "$BUILD/series/frames" \
  --output "$BUILD/series/series.sbnd"

source "$HERE/ios-common.sh"
build_app

python3 -I "$HERE/serve.py" "$BUILD/page" "$BUILD/certs/leaf.pem" "$BUILD/certs/leaf.key" 8443 "$OUT/rows.jsonl" &
PIDS=($!)
python3 "$HERE/wt_server.py" "$BUILD/certs/leaf.pem" "$BUILD/certs/leaf.key" 8444 >"$OUT/wt-aioquic.log" 2>&1 &
PIDS+=($!)
python3 "$HERE/wt_server.py" "$BUILD/certs/leaf.pem" "$BUILD/certs/leaf.key" 8445 --max-sessions >"$OUT/wt-aioquic-sessions.log" 2>&1 &
PIDS+=($!)
"$REPO/target/release/series-server" --port 4433 --bind 0.0.0.0 --series "$BUILD/series/series.sbnd" \
  --cert-pem "$BUILD/certs/leaf.pem" --key-pem "$BUILD/certs/leaf.key" >"$OUT/series-server.log" 2>&1 &
PIDS+=($!)
"$REPO/target/release/series-server" --port 4434 --bind 0.0.0.0 --series "$BUILD/series/series.sbnd" \
  --cert-pem "$BUILD/certs/leaf.pem" --key-pem "$BUILD/certs/leaf.key" \
  --allow-origin probe://app --allow-origin "$NET" >"$OUT/series-server-listed.log" 2>&1 &
PIDS+=($!)
DEVICE=
trap 'kill "${PIDS[@]}"; [[ -z $DEVICE ]] || xcrun simctl delete "$DEVICE" || true' EXIT

DEVICE=$(boot_device "$RUNTIME")
root=$(xcrun simctl list runtimes -j | python3 -I -c 'import json, sys; r = sys.argv[1]
print(next(x["runtimeRoot"] for x in json.load(sys.stdin)["runtimes"] if x["identifier"].endswith(r)))' "$RUNTIME")
for plist in System/Library/Frameworks/WebKit.framework/Info.plist System/Library/Frameworks/Network.framework/Info.plist \
  Applications/MobileSafari.app/Info.plist; do
  echo "$plist $(plutil -extract CFBundleVersion raw "$root/$plist" 2>&1)"
done | tee "$OUT/versions.txt"

url_of() {
  case $1 in
    I-app) echo "probe://app/features.html" ;;
    I-net | safari) echo "$NET/features.html" ;;
  esac
}

server_of() {
  case $1 in
    aioquic) echo "&cases=webTransport&wt=https://probe-host.test:8444/wt" ;;
    aioquic-sessions) echo "&cases=webTransport&wt=https://probe-host.test:8445/wt" ;;
    series-server) echo "&cases=series&series=https://probe-host.test:4433/" ;;
    series-server-listed) echo "&cases=series&series=https://probe-host.test:4434/" ;;
  esac
}

LOADS=()
for route in I-app I-net safari; do for arm in aioquic aioquic-sessions series-server series-server-listed; do LOADS+=("$route:$arm"); done; done
for round in $(seq "$ROUNDS"); do
  for load in $(seeded_order $((SEED + round)) "${LOADS[@]}"); do
    route=${load%%:*} arm=${load#*:} token="$route-$arm-$RUNTIME-$round"
    echo "load $token $(date -u +%T)" | tee -a "$OUT"/wt-aioquic{,-sessions}.log "$OUT/series-server-listed.log" >>"$OUT/series-server.log"
    launch "$DEVICE" "$route" "$(url_of "$route")?route=$route+$arm/$RUNTIME&round=$round&token=$token&report=$NET&hash=$hash&phase=write$(server_of "$arm")"
    echo "$token: $(WAIT_S=1300 wait_row "$DEVICE" "$route" "$token" write)"
  done
done
