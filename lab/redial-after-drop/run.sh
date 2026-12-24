#!/usr/bin/env bash
# The whole run on one macOS runner, Chrome and Safari interleaved (arguments go to $DRIVER, drive.py unless set). Writes run/.
# PAIR=1: Chrome's page serves an optimal-quality pair, its view on 4433 and its exact series on 4434, the other pages left undriven (pair.py; drive.py --pair).
# docs/transport/evidence/redial-after-a-drop.md §3; held_asks.py: docs/client/evidence/where-safari-holds-the-asks.md §3
set -euo pipefail
ADDR=10.77.0.1
FRAMES=80
cd "$(dirname "$0")/../.."
HERE=lab/redial-after-drop
RUN=$HERE/run
BIN=target/release
rm -rf "$RUN" && mkdir -p "$RUN/frames"
OPENSSL=openssl
command -v brew >/dev/null && [[ -x "$(brew --prefix openssl@3 2>/dev/null)/bin/openssl" ]] && OPENSSL="$(brew --prefix openssl@3)/bin/openssl"

{
  sw_vers
  echo "Safari $(defaults read /Applications/Safari.app/Contents/Info CFBundleShortVersionString)"
  echo "Chrome $(defaults read '/Applications/Google Chrome.app/Contents/Info' CFBundleShortVersionString 2>/dev/null || echo none)"
  echo "chromedriver: ${CHROMEWEBDRIVER:-unset}"
  uname -m
} > "$RUN/where.txt" 2>&1
sudo ifconfig lo0 alias "$ADDR"

digest="$(cat client/contract/frames/grey-16.xxh3)"
for i in $(seq -f %03g 0 $((FRAMES - 1))); do cp client/contract/frames/grey-16.j2c "$RUN/frames/$i.htj2k"; done
python3 - "$RUN/metadata.json" "$FRAMES" "$digest" <<'PY'
import json, sys
out, n, d = sys.argv[1], int(sys.argv[2]), sys.argv[3]
json.dump({"frameCount": n, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
           "window": {"center": [30000], "width": [60000], "function": "LINEAR"},
           "digests": {"algorithm": "xxh3-64", "frames": [d] * n}}, open(out, "w"))
PY
"$BIN/pack-series" --metadata "$RUN/metadata.json" --frames "$RUN/frames" --output "$RUN/series.sbnd"
SERVED="$RUN/series.sbnd"
CHROME_METADATA="$RUN/metadata.json"
CHROME_EXACT=()
if [[ -n "${PAIR:-}" ]]; then
  python3 "$HERE/pair.py" "$RUN" "$FRAMES" 160 160
  "$BIN/pack-series" --metadata "$RUN/view.metadata.json" --frames "$RUN/view-frames" --output "$RUN/view.sbnd"
  SERVED="$RUN/view.sbnd"
  CHROME_METADATA="$RUN/view.metadata.json"
  CHROME_EXACT=(--exact-metadata "$RUN/exact.metadata.json" --exact-transport "$RUN/transport-exact.json")
fi

# A local root trusted by the System keychain, and a leaf it signs that meets Apple's TLS rules: short-drops' own.
"$OPENSSL" ecparam -name prime256v1 -genkey -noout | "$OPENSSL" pkcs8 -topk8 -nocrypt -out "$RUN/ca.key"
"$OPENSSL" req -x509 -new -key "$RUN/ca.key" -sha256 -days 10 -subj "/CN=redial root" -out "$RUN/ca.pem" \
  -extensions v3_ca -config <(printf '[req]\ndistinguished_name=dn\n[dn]\n[v3_ca]\nbasicConstraints=critical,CA:TRUE\nkeyUsage=critical,keyCertSign,cRLSign\nsubjectKeyIdentifier=hash\n')
"$OPENSSL" ecparam -name prime256v1 -genkey -noout | "$OPENSSL" pkcs8 -topk8 -nocrypt -out "$RUN/leaf.key"
"$OPENSSL" req -new -key "$RUN/leaf.key" -subj "/CN=localhost" -out "$RUN/leaf.csr"
"$OPENSSL" x509 -req -in "$RUN/leaf.csr" -CA "$RUN/ca.pem" -CAkey "$RUN/ca.key" -CAcreateserial -sha256 -days 10 \
  -out "$RUN/leaf.pem" -extfile <(printf "basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\nsubjectAltName=IP:$ADDR,IP:127.0.0.1,DNS:localhost\n")
sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain "$RUN/ca.pem"
SPKI=$("$OPENSSL" x509 -in "$RUN/leaf.pem" -pubkey -noout | "$OPENSSL" pkey -pubin -outform der | "$OPENSSL" dgst -sha256 -binary | base64)

# Chrome refused the keychain's leaf from the viewer's worker ("certificate unknown"), so its page pins the leaf by hash.
HASH=$("$OPENSSL" x509 -in "$RUN/leaf.pem" -outform der | "$OPENSSL" dgst -sha256 -hex | sed 's/.*= //')
echo "{\"wt_url\": \"https://$ADDR:4433/\", \"cert_sha256\": \"$HASH\", \"client\": \"ts\"}" > "$RUN/transport-chrome.json"
echo "{\"wt_url\": \"https://$ADDR:4433/\", \"client\": \"ts\"}" > "$RUN/transport-safari.json"
echo "{\"wt_url\": \"https://$ADDR:4433/\", \"ws_url\": \"wss://127.0.0.1:4433/\", \"client\": \"ws\"}" > "$RUN/transport-ws.json"
# `ask written`: each ask the server serves, on its clock.
RUST_LOG=series_server::transport::link=debug "$BIN/series-server" --port 4433 --bind 0.0.0.0 --websocket \
  --allow-origin http://127.0.0.1:8765 --allow-origin http://127.0.0.1:8766 --allow-origin http://127.0.0.1:8767 --allow-origin http://127.0.0.1:8768 --allow-origin http://127.0.0.1:8769 --series "$SERVED" \
  --cert-pem "$RUN/leaf.pem" --key-pem "$RUN/leaf.key" > "$RUN/server.log" 2>&1 &
SERVER=$!
if [[ -n "${PAIR:-}" ]]; then
  echo "{\"wt_url\": \"https://$ADDR:4434/\", \"cert_sha256\": \"$HASH\", \"client\": \"ts\"}" > "$RUN/transport-exact.json"
  RUST_LOG=series_server::transport::link=debug "$BIN/series-server" --port 4434 --bind 0.0.0.0 --allow-origin http://127.0.0.1:8765 \
    --series "$RUN/series.sbnd" --cert-pem "$RUN/leaf.pem" --key-pem "$RUN/leaf.key" > "$RUN/server-exact.log" 2>&1 &
  SERVER="$SERVER $!"
fi
python3 server/dev-server.py --port 8765 --metadata "$CHROME_METADATA" --transport "$RUN/transport-chrome.json" ${CHROME_EXACT[@]+"${CHROME_EXACT[@]}"} > "$RUN/page-chrome.log" 2>&1 &
CHROME_PAGE=$!
python3 server/dev-server.py --port 8766 --metadata "$RUN/metadata.json" --transport "$RUN/transport-safari.json" > "$RUN/page-safari.log" 2>&1 &
SAFARI_PAGE=$!
# CURRENT (the page before PR 725's fix) and the WebSocket and VARIANT arms (PR 731's) use the same ports, 8767 on: one or the other.
if [[ -n "${CURRENT:-}" ]]; then
  CURRENT_PAGE=
  if [[ -n "${CURRENT:-}" ]]; then
    mkdir -p "$RUN/current" && cp -R client server "$RUN/current/"
    git show "$CURRENT:client/transport/downloader.js" > "$RUN/current/client/transport/downloader.js"
    python3 "$RUN/current/server/dev-server.py" --port 8767 --metadata "$RUN/metadata.json" --transport "$RUN/transport-chrome.json" > "$RUN/page-current.log" 2>&1 &
    CURRENT_PAGE=$!
  fi
  trap 'kill $SERVER $CHROME_PAGE $SAFARI_PAGE $CURRENT_PAGE 2>/dev/null || true; sudo ifconfig lo0 alias "$ADDR" 2>/dev/null || true' EXIT
  for port in 8765 8766 ${CURRENT:+8767}; do for _ in $(seq 60); do curl -sf -o /dev/null "http://127.0.0.1:$port/" && break; sleep 1; done; done
else
  # The WebSocket arm's page: a secure context on loopback, its socket on 127.0.0.1, which its policy admits.
  python3 server/dev-server.py --port 8767 --metadata "$RUN/metadata.json" --transport "$RUN/transport-ws.json" > "$RUN/page-ws.log" 2>&1 &
  WS_PAGE=$!
  PAGES="127.0.0.1:8765 127.0.0.1:8766 127.0.0.1:8767"
  # VARIANT: a copy of the viewer variant.sh made, its Chrome and Safari pages on 8768 and 8769.
  if [[ -n "${VARIANT:-}" ]]; then
    python3 "$VARIANT/server/dev-server.py" --port 8768 --metadata "$RUN/metadata.json" --transport "$RUN/transport-chrome.json" > "$RUN/page-chrome-variant.log" 2>&1 &
    WS_PAGE="$WS_PAGE $!"
    python3 "$VARIANT/server/dev-server.py" --port 8769 --metadata "$RUN/metadata.json" --transport "$RUN/transport-safari.json" > "$RUN/page-safari-variant.log" 2>&1 &
    WS_PAGE="$WS_PAGE $!"
    PAGES="$PAGES 127.0.0.1:8768 127.0.0.1:8769"
  fi
  trap 'kill $SERVER $CHROME_PAGE $SAFARI_PAGE $WS_PAGE 2>/dev/null || true; sudo ifconfig lo0 alias "$ADDR" 2>/dev/null || true' EXIT
  for page in $PAGES; do for _ in $(seq 60); do curl -sf -o /dev/null "http://$page/" && break; sleep 1; done; done
fi
cat "$RUN/where.txt"

sudo safaridriver --enable
if [[ -n "${CURRENT:-}" ]]; then
  python3 "$HERE/drive.py" --out "$RUN" --addr "$ADDR" --spki "$SPKI" "$@"
  python3 "$HERE/netlog.py" --trim "$RUN"
else
  python3 "$HERE/${DRIVER:-drive.py}" --out "$RUN" --addr "$ADDR" --spki "$SPKI" "$@"
fi
