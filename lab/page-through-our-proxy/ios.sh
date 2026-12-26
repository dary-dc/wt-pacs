#!/usr/bin/env bash
# The release's page in a WKWebView on one iOS runtime, through the relay or straight: docs/app/evidence/page-through-our-proxy.md §2.
#   RUNTIME=iOS-26-5 SEED=S [ROUNDS=3] lab/page-through-our-proxy/ios.sh OUT
#   macOS with Xcode; series-server and pack-series in target/release, page-relay there too, the page's transport built
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
BIN="$REPO/target/release"
BUNDLE=net.wtpacs.proxiedpage
HOST=probe-host.test
FRAMES=80
OPENSSL=openssl
command -v brew > /dev/null && [[ -x "$(brew --prefix openssl@3 2>/dev/null)/bin/openssl" ]] && OPENSSL="$(brew --prefix openssl@3)/bin/openssl"
B="$OUT/build" && mkdir -p "$B/frames"
: > "$OUT/rows.jsonl"

ADDR=$(ifconfig | awk '/inet / && $2 != "127.0.0.1" {print $2; exit}')
grep -q " $HOST\$" /etc/hosts || echo "$ADDR $HOST" | sudo tee -a /etc/hosts
FRAME="$REPO/client/contract/frames/grey-16"
for i in $(seq -f %03g 0 $((FRAMES - 1))); do cp "$FRAME.j2c" "$B/frames/$i.htj2k"; done
python3 - "$B/metadata.json" "$FRAMES" "$(cat "$FRAME.xxh3")" <<'PY'
import json, sys
out, n, d = sys.argv[1], int(sys.argv[2]), sys.argv[3]
json.dump({"frameCount": n, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
           "window": {"center": [30000], "width": [60000], "function": "LINEAR"},
           "digests": {"algorithm": "xxh3-64", "frames": [d] * n}}, open(out, "w"))
PY
"$BIN/pack-series" --metadata "$B/metadata.json" --frames "$B/frames" --output "$B/series.sbnd" > /dev/null

"$OPENSSL" ecparam -name prime256v1 -genkey -noout | "$OPENSSL" pkcs8 -topk8 -nocrypt -out "$B/ca.key"
"$OPENSSL" req -x509 -new -key "$B/ca.key" -sha256 -days 10 -subj "/CN=proxied-page root" -out "$B/ca.pem" \
  -extensions v3_ca -config <(printf '[req]\ndistinguished_name=dn\n[dn]\n[v3_ca]\nbasicConstraints=critical,CA:TRUE\nkeyUsage=critical,keyCertSign,cRLSign\nsubjectKeyIdentifier=hash\n')
"$OPENSSL" ecparam -name prime256v1 -genkey -noout | "$OPENSSL" pkcs8 -topk8 -nocrypt -out "$B/leaf.key"
"$OPENSSL" req -new -key "$B/leaf.key" -subj "/CN=$HOST" -out "$B/leaf.csr"
"$OPENSSL" x509 -req -in "$B/leaf.csr" -CA "$B/ca.pem" -CAkey "$B/ca.key" -CAcreateserial -sha256 -days 10 -out "$B/leaf.pem" \
  -extfile <(printf "basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\nsubjectAltName=DNS:$HOST\n")
cat "$B/leaf.pem" "$B/ca.pem" > "$B/chain.pem"

echo "{\"wt_url\": \"https://$HOST:4433/\", \"ws_url\": \"wss://$HOST:4433/\"}" > "$B/transport.json"
"$BIN/series-server" --port 4433 --bind 0.0.0.0 --websocket --allow-origin "https://$HOST:8443" --series "$B/series.sbnd" \
  --cert-pem "$B/chain.pem" --key-pem "$B/leaf.key" > "$OUT/series-server.log" 2>&1 &
PIDS=($!)
python3 "$REPO/server/dev-server.py" --port 8443 --bind "$ADDR" --metadata "$B/metadata.json" --transport "$B/transport.json" \
  --cert "$B/chain.pem" --key "$B/leaf.key" > "$OUT/page.log" 2>&1 &
PIDS+=($!)
"$BIN/page-relay" server --listen 0.0.0.0:4434 --target "$ADDR:8443" --target 127.0.0.1:4433 > "$OUT/relay-server.out" 2> "$OUT/relay-server.log" &
PIDS+=($!)
for _ in $(seq 60); do curl -sf --cacert "$B/ca.pem" -o /dev/null "https://$HOST:8443/" && break; sleep 1; done
curl -sf --cacert "$B/ca.pem" -o /dev/null "https://$HOST:8443/" || { echo "the page is not served"; cat "$OUT/page.log"; exit 1; }
DEVICE=
trap 'kill "${PIDS[@]}" 2>/dev/null || true; [[ -z $DEVICE ]] || xcrun simctl delete "$DEVICE" || true' EXIT
for _ in $(seq 40); do grep -q cert_sha256= "$OUT/relay-server.out" && break; sleep 0.5; done
PIN=$(sed -n 's/^cert_sha256=//p' "$OUT/relay-server.out")

app="$B/ProxiedPage.app" && mkdir -p "$app"
python3 -I - "$app/Info.plist" "$BUNDLE" <<'PY'
import plistlib, sys
path, bundle = sys.argv[1:]
plistlib.dump({"CFBundleIdentifier": bundle, "CFBundleExecutable": "ProxiedPage", "CFBundleName": "ProxiedPage",
               "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.0", "CFBundleVersion": "1",
               "CFBundleSupportedPlatforms": ["iPhoneSimulator"], "MinimumOSVersion": "17.0", "UIDeviceFamily": [1],
               "LSRequiresIPhoneOS": True, "UILaunchScreen": {}}, open(path, "wb"))
PY
xcrun --sdk iphonesimulator swiftc -O -parse-as-library -target "$(uname -m)-apple-ios17.0-simulator" \
  "$HERE/ios/ProxiedPage.swift" -o "$app/ProxiedPage"
codesign --force --sign - "$app"
DEVICE=$(xcrun simctl create "proxied-$RUNTIME" "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$RUNTIME")
{ xcrun simctl boot "$DEVICE"; xcrun simctl bootstatus "$DEVICE" -b > /dev/null
  xcrun simctl keychain "$DEVICE" add-root-cert "$B/ca.pem"; xcrun simctl install "$DEVICE" "$app"; } >&2

phone_end() {
  pkill -f "page-relay phone" 2> /dev/null || true
  "$BIN/page-relay" phone --listen 127.0.0.1:8118 --server 127.0.0.1:4434 --cert-sha256 "$PIN" \
    --origin "$HOST:8443" --origin "$HOST:4433" "$@" 2>> "$OUT/relay-phone.log" &
  PIDS+=($!)
  sleep 1
}
counts() {
  printf '{"page_tunnels": %d, "socket_tunnels": %d, "webtransport": %d}\n' \
    "$(grep -c "stream to $ADDR:8443 open" "$OUT/relay-server.log" || true)" \
    "$(grep -c 'stream to 127.0.0.1:4433 open' "$OUT/relay-server.log" || true)" \
    "$(grep -c 'session path' "$OUT/series-server.log" || true)"
}

root=$(xcrun simctl list runtimes -j | python3 -I -c 'import json, sys; r = sys.argv[1]
print(next(x["runtimeRoot"] for x in json.load(sys.stdin)["runtimes"] if x["identifier"].endswith(r)))' "$RUNTIME")
echo "WebKit $(plutil -extract CFBundleVersion raw "$root/System/Library/Frameworks/WebKit.framework/Info.plist")" | tee "$OUT/versions.txt"
# proxied-ws: the page told to take its WebSocket (`?client=ws`), since iOS's WebTransport may go round the proxy (§Results).
python3 -I - "$SEED" "${ROUNDS:-3}" > "$OUT/plan.jsonl" <<'PY'
import json, random, sys
seed, rounds = sys.argv[1], int(sys.argv[2])
for r in range(rounds):
    units = [{"round": r, "arm": a, "visit": "open", "mutant": None} for a in ("direct", "proxied", "proxied-ws")]
    random.Random(f"{seed}:{r}").shuffle(units)
    print(*map(json.dumps, units), sep="\n")
for m in ("alter", "unused"):
    print(json.dumps({"round": rounds, "arm": "proxied-ws", "visit": "open", "mutant": m}))
PY
k=0
while read -r -u 3 unit; do
  k=$((k + 1))
  read -r arm mutant < <(python3 -c 'import json,sys; u=json.loads(sys.argv[1]); print(u["arm"], u["mutant"] or "-")' "$unit")
  phone_end $([[ $mutant == alter ]] && echo "--alter-byte 100000")
  proxy=()
  [[ $arm == proxied* && $mutant != unused ]] && proxy=(--proxy 127.0.0.1:8118)
  query=preset=nearby
  [[ $arm == proxied-ws ]] && query+="&client=ws"
  before=$(counts)
  result="$(xcrun simctl get_app_container "$DEVICE" "$BUNDLE" data)/Documents/result.json"
  rm -f "$result"
  echo "unit $k: $unit"
  xcrun simctl launch --terminate-running-process "$DEVICE" "$BUNDLE" --url "https://$HOST:8443/?$query" \
    --token "$k" --seconds 240 ${proxy[@]+"${proxy[@]}"} > /dev/null
  for _ in $(seq 300); do [[ -s $result ]] && break; sleep 1; done
  sleep 5
  [[ -s $result ]] || xcrun simctl io "$DEVICE" screenshot "$OUT/unit-$k-timeout.png" > /dev/null 2>&1 || true
  python3 -I - "$unit" "$before" "$(counts)" "$result" >> "$OUT/rows.jsonl" <<'PY'
import json, re, sys
unit, before, after, path = json.loads(sys.argv[1]), json.loads(sys.argv[2]), json.loads(sys.argv[3]), sys.argv[4]
try:
    native = json.load(open(path))
except (OSError, ValueError):
    native = {}
status = (native.get("page") or {}).get("status") or ""
m = re.search(r"received (\d+), exact (\d+), not exact (\d+), no digest (\d+)", status)
r, e, ne, nd = map(int, m.groups()) if m else (0, 0, 0, 0)
server = {k: after[k] - before[k] for k in after}
through = server["socket_tunnels"] > 0 and server["webtransport"] == 0
row = {**unit, "system": "ios", "native": native, "server": server, "checks": {
    "first_picture": bool(re.match(r"^1 / \d+$", (native.get("page") or {}).get("number") or "")) or r > 0,
    "exact_all": r > 0 and e == r and ne == 0 and nd == 0, "no_error": "error: " not in status and "loadError" not in native,
    "fill_ended": bool(re.search(r"· fill \d+ ms", status)),
    "through_relay": through if unit["arm"].startswith("proxied") else not through}}
print(json.dumps(row))
PY
  tail -1 "$OUT/rows.jsonl" | cut -c1-400
done 3< "$OUT/plan.jsonl"
python3 "$HERE/visit.py" read "$OUT/rows.jsonl" | tee "$OUT/summary.txt"
