#!/usr/bin/env bash
# The whole run on a macOS runner: fixture, a trusted certificate, the server and the page, Safari. Writes run/.
# docs/transport/evidence/safari-session.md §Protocol; as set, its §Rerun 2026-12-22 (128 KiB frames, arms alternating).
set -euo pipefail
export FRAME_KIB=128
cd "$(dirname "$0")/../.."
RUN=lab/safari-session/run
BIN=target/release
rm -rf "$RUN" && mkdir -p "$RUN"
OPENSSL=openssl
command -v brew >/dev/null && [[ -x "$(brew --prefix openssl@3 2>/dev/null)/bin/openssl" ]] && OPENSSL="$(brew --prefix openssl@3)/bin/openssl"

{
  sw_vers
  echo "Safari $(defaults read /Applications/Safari.app/Contents/Info CFBundleShortVersionString) ($(defaults read /Applications/Safari.app/Contents/Info CFBundleVersion))"
  uname -m
  "$OPENSSL" version
} | tee "$RUN/where.txt"

python3 lab/safari-session/make_series.py "$RUN"
"$BIN/pack-series" --metadata "$RUN/metadata.json" --frames "$RUN/frames" --output "$RUN/series.sbnd"

# A local root trusted by the System keychain, and a leaf it signs that meets Apple's TLS rules.
"$OPENSSL" ecparam -name prime256v1 -genkey -noout | "$OPENSSL" pkcs8 -topk8 -nocrypt -out "$RUN/ca.key"
"$OPENSSL" req -x509 -new -key "$RUN/ca.key" -sha256 -days 10 -subj "/CN=safari-session root" -out "$RUN/ca.pem" \
  -extensions v3_ca -config <(printf '[req]\ndistinguished_name=dn\n[dn]\n[v3_ca]\nbasicConstraints=critical,CA:TRUE\nkeyUsage=critical,keyCertSign,cRLSign\nsubjectKeyIdentifier=hash\n')
"$OPENSSL" ecparam -name prime256v1 -genkey -noout | "$OPENSSL" pkcs8 -topk8 -nocrypt -out "$RUN/leaf.key"
"$OPENSSL" req -new -key "$RUN/leaf.key" -subj "/CN=localhost" -out "$RUN/leaf.csr"
"$OPENSSL" x509 -req -in "$RUN/leaf.csr" -CA "$RUN/ca.pem" -CAkey "$RUN/ca.key" -CAcreateserial -sha256 -days 10 \
  -out "$RUN/leaf.pem" -extfile <(printf 'basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\nsubjectAltName=IP:127.0.0.1,DNS:localhost\n')
sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain "$RUN/ca.pem"
security verify-cert -c "$RUN/leaf.pem" -p ssl -s 127.0.0.1 | tee -a "$RUN/where.txt"

echo '{"wt_url": "https://127.0.0.1:4433/"}' > "$RUN/transport.json"
"$BIN/series-server" --port 4433 --bind 127.0.0.1 --websocket --series "$RUN/series.sbnd" \
  --cert-pem "$RUN/leaf.pem" --key-pem "$RUN/leaf.key" > "$RUN/server.log" 2>&1 &
SERVER=$!
python3 server/dev-server.py --port 8765 --metadata "$RUN/metadata.json" --transport "$RUN/transport.json" > "$RUN/page.log" 2>&1 &
PAGE=$!
trap 'kill $SERVER $PAGE 2>/dev/null || true' EXIT
for _ in $(seq 60); do curl -sf -o /dev/null http://127.0.0.1:8765/lab/safari-session/page.html && break; sleep 1; done
curl -sf --cacert "$RUN/ca.pem" -o /dev/null -w 'the WebSocket port answers TLS: %{http_code}\n' https://127.0.0.1:4433/ || echo "the WebSocket port: curl $?"

sudo safaridriver --enable
python3 lab/safari-session/drive.py --out "$RUN" --alternate
