#!/usr/bin/env bash
# §13's steps on the product's viewer in WKWebView in a macOS app (M-app, M-net) and in Safari, loads in a seeded order:
#   mac-paint-steps.sh   (beats.sh applied to this checkout first; the server and packer built for macOS)
# docs/queue/ENGINE-FIXES-FOR-THE-APP/page.md on claude/work-ledger. Rows land in out/held.jsonl, the server's log in out/server.log.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
OUT="${OUT:-$HERE/out}"
ROUNDS="${ROUNDS:-3}"
SEED=1224
FRAMES=80
NET=https://probe-host.test:8443
BUILD="$OUT/build"
ROWS="$OUT/held.jsonl"
mkdir -p "$BUILD"
: >"$ROWS"
grep -q 'beat.js' "$REPO/client/view/view-worker.js" || { echo "beats.sh not applied"; exit 1; }

"$HERE/certs.sh" "$BUILD/certs"
hash=$(openssl x509 -in "$BUILD/certs/leaf.pem" -outform der | openssl dgst -sha256 -hex | sed 's/.*= //')
sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain "$BUILD/certs/ca.pem"

P="$BUILD/page"
mkdir -p "$P/lab/redial-after-drop" "$P/lab/devices/features-probe" "$P/series" "$P/wt" "$BUILD/series/frames"
cp -R "$REPO/client" "$P/" && find "$P/client" -name node_modules -prune -exec rm -rf {} +
cp "$REPO/lab/redial-after-drop/beat.js" "$P/lab/redial-after-drop/"
cp "$HERE/paint-steps.js" "$P/lab/devices/features-probe/"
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
echo "{\"wt_url\": \"https://probe-host.test:4433/\", \"ws_url\": \"wss://probe-host.test:4433/\", \"cert_sha256\": \"$hash\", \"client\": \"ts\"}" >"$P/wt/dev-transport.json"

app="$BUILD/Probe.app/Contents"
mkdir -p "$app/MacOS" "$app/Resources"
python3 -I - "$app/Info.plist" <<'PY'
import plistlib, sys
plistlib.dump({"CFBundleIdentifier": "net.wtpacs.macshellprobe", "CFBundleExecutable": "Probe", "CFBundleName": "Probe",
               "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.0", "CFBundleVersion": "1",
               "NSPrincipalClass": "NSApplication", "LSMinimumSystemVersion": "14.0"}, open(sys.argv[1], "wb"))
PY
xcrun swiftc -O "$REPO/lab/devices/mac-shell-probe/Probe.swift" -o "$app/MacOS/Probe"
cp -R "$P" "$app/Resources/page"
cp "$BUILD/certs/ca.der" "$app/Resources/"
codesign --force --sign - "$BUILD/Probe.app"

python3 -I "$HERE/serve.py" "$P" "$BUILD/certs/leaf.pem" "$BUILD/certs/leaf.key" 8443 "$ROWS" >"$OUT/serve.log" 2>&1 &
PIDS=($!)
RUST_LOG=series_server::transport::link=debug "$REPO/target/release/series-server" --port 4433 --bind 0.0.0.0 --websocket \
  --series "$BUILD/series/series.sbnd" --cert-pem "$BUILD/certs/leaf.pem" --key-pem "$BUILD/certs/leaf.key" \
  --allow-origin probe://app --allow-origin "$NET" >"$OUT/server.log" 2>&1 &
PIDS+=($!)
sudo safaridriver --enable
safaridriver --port 4444 >"$OUT/safaridriver.log" 2>&1 &
PIDS+=($!)
trap 'kill "${PIDS[@]}" 2>/dev/null || true; pkill -x Probe || true' EXIT
for _ in $(seq 60); do curl -sf -o /dev/null http://127.0.0.1:4444/status && break; sleep 1; done
for _ in $(seq 60); do curl -sf -o /dev/null --cacert "$BUILD/certs/ca.pem" "$NET/client/viewer/index.html" && break; sleep 1; done

{
  sw_vers
  echo "Safari $(defaults read /Applications/Safari.app/Contents/Info CFBundleShortVersionString) $(defaults read /Applications/Safari.app/Contents/Info CFBundleVersion)"
  for kit in /System/Library/Frameworks/WebKit.framework /System/Cryptexes/App/System/Library/Frameworks/WebKit.framework; do
    echo "$kit $(defaults read "$kit/Versions/A/Resources/Info" CFBundleVersion 2>&1 | head -1)"
  done
  uname -m
} | tee "$OUT/versions.txt"

# A new safaridriver session a load; its id is kept for finish().
safari() {
  python3 -I - "$1" <<'PY'
import json, sys, urllib.request
def call(method, path, body=None):
    req = urllib.request.Request(f"http://127.0.0.1:4444{path}", method=method,
                                 data=None if body is None else json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=60))
session = call("POST", "/session", {"capabilities": {"alwaysMatch": {"browserName": "safari"}}})["value"]["sessionId"]
print(session, flush=True)
call("POST", f"/session/{session}/url", {"url": sys.argv[1]})
PY
}

launch() {
  local route=$1 url=$2
  case $route in
    safari) safari "$url" >"$OUT/session" 2>>"$OUT/safari.log" & ;;
    *) "$app/MacOS/Probe" --url "$url" >>"$OUT/app.log" 2>&1 & ;;
  esac
}

finish() {
  local route=$1
  ps -axo comm | grep -i 'webkit\|safari' | sort -u >"$OUT/procs-$token.txt" || true
  screencapture -x "$OUT/held-$order-$token.png" 2>/dev/null || true
  if [[ $route == safari ]]; then
    curl -s -X DELETE "http://127.0.0.1:4444/session/$(cat "$OUT/session")" >/dev/null || true
  else
    pkill -x Probe || true
  fi
  sleep 3
}

wait_row() {
  for _ in $(seq 300); do
    python3 -I "$HERE/has_row.py" "$ROWS" "$1" steps && { echo row; return; }
    sleep 1
  done
  echo timeout
}

seeded_order() {
  python3 -I -c 'import random, sys; c = sys.argv[2:]; random.Random(int(sys.argv[1])).shuffle(c); print(*c)' "$@"
}

url_of() {
  case $1 in
    M-app) echo "probe://app/client/viewer/index.html" ;;
    M-net | safari) echo "$NET/client/viewer/index.html" ;;
  esac
}

LOADS=()
for route in M-app M-net safari; do for arm in 500ms after-restore; do LOADS+=("$route:$arm"); done; done
order=0
for round in $(seq "$ROUNDS"); do
  for load in $(seeded_order $((SEED + round)) "${LOADS[@]}"); do
    route=${load%%:*} arm=${load#*:} token="$route-$arm-$round"
    launch "$route" "$(url_of "$route")?preset=on-demand&telemetry=1&steps=$arm&order=$order&round=$round&route=$route&token=$token&report=$NET&frames=$FRAMES"
    echo "$token: $(wait_row "$token")"
    finish "$route"
    order=$((order + 1))
  done
done
