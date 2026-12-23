#!/usr/bin/env bash
# The whole run on a macOS runner for one browser (arguments go to drive.py): where it runs, the servers, then the asking and the quiet rounds. Writes run/.
# docs/transport/evidence/short-drops.md §Protocol
set -euo pipefail
export FRAME_KIB=128
ADDR=10.77.0.1
cd "$(dirname "$0")/../.."
HERE=lab/short-drops
RUN=$HERE/run
BIN=target/release
rm -rf "$RUN" && mkdir -p "$RUN"
OPENSSL=openssl
command -v brew >/dev/null && [[ -x "$(brew --prefix openssl@3 2>/dev/null)/bin/openssl" ]] && OPENSSL="$(brew --prefix openssl@3)/bin/openssl"

{
  sw_vers
  echo "Safari $(defaults read /Applications/Safari.app/Contents/Info CFBundleShortVersionString)"
  echo "Chrome $(defaults read '/Applications/Google Chrome.app/Contents/Info' CFBundleShortVersionString 2>/dev/null || echo none)"
  echo "Firefox $(defaults read /Applications/Firefox.app/Contents/Info CFBundleShortVersionString 2>/dev/null || echo none)"
  echo "chromedriver: ${CHROMEWEBDRIVER:-unset}; geckodriver: ${GECKOWEBDRIVER:-unset}"
  caddy version
  uname -m
  echo "--- pf before"; sudo pfctl -s info 2>&1 | head -3 || true
} > "$RUN/where.txt" 2>&1
sudo ifconfig lo0 alias "$ADDR"
sudo pfctl -q -f "$HERE/pass.conf"
sudo pfctl -e 2>&1 | tail -1 >> "$RUN/where.txt" || true

python3 lab/safari-session/make_series.py "$RUN"
"$BIN/pack-series" --metadata "$RUN/metadata.json" --frames "$RUN/frames" --output "$RUN/series.sbnd"

# A local root trusted by the System keychain, and a leaf it signs that meets Apple's TLS rules.
"$OPENSSL" ecparam -name prime256v1 -genkey -noout | "$OPENSSL" pkcs8 -topk8 -nocrypt -out "$RUN/ca.key"
"$OPENSSL" req -x509 -new -key "$RUN/ca.key" -sha256 -days 10 -subj "/CN=short-drops root" -out "$RUN/ca.pem" \
  -extensions v3_ca -config <(printf '[req]\ndistinguished_name=dn\n[dn]\n[v3_ca]\nbasicConstraints=critical,CA:TRUE\nkeyUsage=critical,keyCertSign,cRLSign\nsubjectKeyIdentifier=hash\n')
"$OPENSSL" ecparam -name prime256v1 -genkey -noout | "$OPENSSL" pkcs8 -topk8 -nocrypt -out "$RUN/leaf.key"
"$OPENSSL" req -new -key "$RUN/leaf.key" -subj "/CN=localhost" -out "$RUN/leaf.csr"
"$OPENSSL" x509 -req -in "$RUN/leaf.csr" -CA "$RUN/ca.pem" -CAkey "$RUN/ca.key" -CAcreateserial -sha256 -days 10 \
  -out "$RUN/leaf.pem" -extfile <(printf "basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\nsubjectAltName=IP:$ADDR,IP:127.0.0.1,DNS:localhost\n")
sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain "$RUN/ca.pem"
SPKI=$("$OPENSSL" x509 -in "$RUN/leaf.pem" -pubkey -noout | "$OPENSSL" pkey -pubin -outform der | "$OPENSSL" dgst -sha256 -binary | base64)

echo "{\"wt_url\": \"https://$ADDR:4433/\", \"h3_origin\": \"https://$ADDR:4434\"}" > "$RUN/transport.json"
"$BIN/series-server" --port 4433 --bind 0.0.0.0 --allow-origin http://127.0.0.1:8765 --websocket --series "$RUN/series.sbnd" \
  --cert-pem "$RUN/leaf.pem" --key-pem "$RUN/leaf.key" > "$RUN/server.log" 2>&1 &
SERVER=$!
# The HTTP/3 arm's server: the same frames as files, HTTP/3 offered by Alt-Svc on the same port.
cat > "$RUN/Caddyfile" <<CADDY
{
	auto_https off
	admin off
	servers {
		protocols h1 h2 h3
	}
}
https://$ADDR:4434 {
	tls $PWD/$RUN/leaf.pem $PWD/$RUN/leaf.key
	header Access-Control-Allow-Origin *
	header Timing-Allow-Origin *
	header Cache-Control no-store
	root * $PWD/$RUN/frames
	file_server
}
CADDY
caddy run --config "$RUN/Caddyfile" --adapter caddyfile > "$RUN/caddy.log" 2>&1 &
CADDY=$!
python3 server/dev-server.py --port 8765 --metadata "$RUN/metadata.json" --transport "$RUN/transport.json" > "$RUN/page.log" 2>&1 &
PAGE=$!
trap 'kill $SERVER $CADDY $PAGE 2>/dev/null || true; sudo pfctl -q -F states -f lab/short-drops/pass.conf || true' EXIT
for _ in $(seq 60); do curl -sf -o /dev/null http://127.0.0.1:8765/lab/short-drops/page.html && break; sleep 1; done

{
  echo "--- the servers answer"
  curl -s --cacert "$RUN/ca.pem" -o /dev/null -w 'WebSocket port, TLS: %{http_code}\n' "https://$ADDR:4433/" || echo "WebSocket port: curl $?"
  curl -s --cacert "$RUN/ca.pem" -o /dev/null -D - "https://$ADDR:4434/000.htj2k" | grep -i -E '^HTTP|^alt-svc' || echo "HTTP/3 server: curl $?"
  echo "--- the dropped cut's filter, checked: a request while it holds, then after"
  sudo pfctl -q -F states -f "$HERE/drop.conf"
  curl -s --max-time 2 --cacert "$RUN/ca.pem" -o /dev/null -w 'during: %{http_code}\n' "https://$ADDR:4434/000.htj2k" || echo "during: curl $? (dropped)"
  ifconfig lo0 | grep -c "$ADDR" | sed 's/^/address present during: /'
  sudo pfctl -q -F states -f "$HERE/pass.conf"
  curl -s --max-time 2 --cacert "$RUN/ca.pem" -o /dev/null -w 'after: %{http_code}\n' "https://$ADDR:4434/000.htj2k" || echo "after: curl $?"
} >> "$RUN/where.txt" 2>&1
cat "$RUN/where.txt"

[[ " $* " == *" --browser safari "* ]] && sudo safaridriver --enable
python3 "$HERE/drive.py" --out "$RUN" --addr "$ADDR" --spki "$SPKI" "$@"
python3 "$HERE/drive.py" --out "$RUN" --addr "$ADDR" --spki "$SPKI" --quiet "$@"
