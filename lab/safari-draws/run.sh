#!/usr/bin/env bash
# The release opened in Safari and Chrome on one macOS runner: docs/client/evidence/safari-draws-the-release.md §2.
# $1: the release's tree, already built (target/release, the TS client, the decoders). Writes lab/safari-draws/run/.
# AFTER, if set: a second tree whose pages are served ten ports on (draws.py --after): docs/client/evidence/bitmap-hand-off.md §3.
set -euo pipefail
RELEASE="$(cd "$1" && pwd)"
shift
ADDR=10.77.0.1
FRAMES=80
cd "$(dirname "$0")"
HERE="$(pwd)"
RUN="$HERE/run"
BIN="$RELEASE/target/release"
rm -rf "$RUN" && mkdir -p "$RUN/frames"
OPENSSL=openssl
command -v brew >/dev/null && [[ -x "$(brew --prefix openssl@3 2>/dev/null)/bin/openssl" ]] && OPENSSL="$(brew --prefix openssl@3)/bin/openssl"

{
  sw_vers
  echo "Safari $(defaults read /Applications/Safari.app/Contents/Info CFBundleShortVersionString)"
  echo "Chrome $(defaults read '/Applications/Google Chrome.app/Contents/Info' CFBundleShortVersionString 2>/dev/null || echo none)"
  echo "release $(git -C "$RELEASE" rev-parse HEAD)"
  [[ -n "${AFTER:-}" ]] && echo "after: $(cat "$AFTER/TREE" 2>/dev/null)"
  uname -m
} > "$RUN/where.txt" 2>&1
cat "$RUN/where.txt"
sudo ifconfig lo0 alias "$ADDR"

FRAME="$RELEASE/client/contract/frames/grey-16"
digest="$(cat "$FRAME.xxh3")"
for i in $(seq -f %03g 0 $((FRAMES - 1))); do cp "$FRAME.j2c" "$RUN/frames/$i.htj2k"; done
python3 - "$RUN/metadata.json" "$FRAMES" "$digest" <<'PY'
import json, sys
out, n, d = sys.argv[1], int(sys.argv[2]), sys.argv[3]
json.dump({"frameCount": n, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
           "window": {"center": [30000], "width": [60000], "function": "LINEAR"},
           "digests": {"algorithm": "xxh3-64", "frames": [d] * n}}, open(out, "w"))
PY
"$BIN/pack-series" --metadata "$RUN/metadata.json" --frames "$RUN/frames" --output "$RUN/series.sbnd"

# A local root in the System keychain and a leaf it signs, as lab/redial-after-drop/run.sh makes them for Safari.
"$OPENSSL" ecparam -name prime256v1 -genkey -noout | "$OPENSSL" pkcs8 -topk8 -nocrypt -out "$RUN/ca.key"
"$OPENSSL" req -x509 -new -key "$RUN/ca.key" -sha256 -days 10 -subj "/CN=draws root" -out "$RUN/ca.pem" \
  -extensions v3_ca -config <(printf '[req]\ndistinguished_name=dn\n[dn]\n[v3_ca]\nbasicConstraints=critical,CA:TRUE\nkeyUsage=critical,keyCertSign,cRLSign\nsubjectKeyIdentifier=hash\n')
"$OPENSSL" ecparam -name prime256v1 -genkey -noout | "$OPENSSL" pkcs8 -topk8 -nocrypt -out "$RUN/leaf.key"
"$OPENSSL" req -new -key "$RUN/leaf.key" -subj "/CN=localhost" -out "$RUN/leaf.csr"
"$OPENSSL" x509 -req -in "$RUN/leaf.csr" -CA "$RUN/ca.pem" -CAkey "$RUN/ca.key" -CAcreateserial -sha256 -days 10 \
  -out "$RUN/leaf.pem" -extfile <(printf "basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\nsubjectAltName=IP:$ADDR,IP:127.0.0.1,DNS:localhost\n")
sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain "$RUN/ca.pem"
SPKI=$("$OPENSSL" x509 -in "$RUN/leaf.pem" -pubkey -noout | "$OPENSSL" pkey -pubin -outform der | "$OPENSSL" dgst -sha256 -binary | base64)
HASH=$("$OPENSSL" x509 -in "$RUN/leaf.pem" -outform der | "$OPENSSL" dgst -sha256 -hex | sed 's/.*= //')

# Pages: 8765 Chrome over WebTransport (the leaf pinned by hash), 8766 Safari over WebTransport, 8767 Safari over the WebSocket.
echo "{\"wt_url\": \"https://$ADDR:4433/\", \"cert_sha256\": \"$HASH\", \"client\": \"ts\"}" > "$RUN/transport-chrome.json"
echo "{\"wt_url\": \"https://$ADDR:4433/\", \"client\": \"ts\"}" > "$RUN/transport-safari.json"
echo "{\"wt_url\": \"https://$ADDR:4433/\", \"ws_url\": \"wss://127.0.0.1:4433/\", \"client\": \"ws\"}" > "$RUN/transport-ws.json"
"$BIN/series-server" --port 4433 --bind 0.0.0.0 --websocket \
  --allow-origin http://127.0.0.1:8765 --allow-origin http://127.0.0.1:8766 --allow-origin http://127.0.0.1:8767 \
  --allow-origin http://127.0.0.1:8775 --allow-origin http://127.0.0.1:8776 --allow-origin http://127.0.0.1:8777 --series "$RUN/series.sbnd" \
  --cert-pem "$RUN/leaf.pem" --key-pem "$RUN/leaf.key" > "$RUN/server.log" 2>&1 &
PIDS=$!
for page in 8765:chrome 8766:safari 8767:ws; do
  python3 "$RELEASE/server/dev-server.py" --port "${page%:*}" --metadata "$RUN/metadata.json" --transport "$RUN/transport-${page#*:}.json" > "$RUN/page-${page#*:}.log" 2>&1 &
  PIDS="$PIDS $!"
  if [[ -n "${AFTER:-}" ]]; then
    python3 "$AFTER/server/dev-server.py" --port "$((${page%:*} + 10))" --metadata "$RUN/metadata.json" --transport "$RUN/transport-${page#*:}.json" > "$RUN/page-${page#*:}-after.log" 2>&1 &
    PIDS="$PIDS $!"
  fi
done
python3 -m http.server 8768 --bind 127.0.0.1 --directory "$HERE" > "$RUN/page-probe.log" 2>&1 &
PIDS="$PIDS $!"
trap 'kill $PIDS 2>/dev/null || true' EXIT
for port in 8765 8766 8767 8768 ${AFTER:+8775 8776 8777}; do for _ in $(seq 60); do curl -sf -o /dev/null "http://127.0.0.1:$port/" && break; sleep 1; done; done

sudo safaridriver --enable
# DRIVER=ways.py: the three ways to paint on this tree, docs/client/evidence/safari-paint-three-ways.md §3.
if [[ "${DRIVER:-}" == ways.py ]]; then python3 "$HERE/ways.py" --out "$RUN" --spki "$SPKI" --frames "$FRAMES" ${ARMS:+--arms "$ARMS"} "$@"; exit; fi
python3 "$HERE/draws.py" --out "$RUN" --spki "$SPKI" --frames "$FRAMES" ${AFTER:+--after} "$@"
