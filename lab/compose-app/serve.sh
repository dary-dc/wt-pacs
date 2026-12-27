# The runner's side of a visit, sourced by android/run.sh and ios/run.sh: the series' server under --raw-quic and
# OUT/visit.json (its address, its certificate's hash, the series' metadata), which run.sh puts in the app's files.
#   serve SERIES.sbnd METADATA.json OUT HOST     sets SERVED (its pid); HOST is the address the app dials
SERVER_PORT=4433

serve() {
  local sbnd=$1 metadata=$2 out=$3 host=$4 bin="${CARGO_TARGET_DIR:-$ROOT/target}/release" hash
  mkdir -p "$out/host"
  "${OPENSSL:-openssl}" req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$out/host/key.pem" -out "$out/host/cert.pem" \
    -days 2 -nodes -subj '/CN=localhost' -addext 'basicConstraints=critical,CA:FALSE' \
    -addext 'keyUsage=critical,digitalSignature' -addext 'extendedKeyUsage=serverAuth' \
    -addext "subjectAltName=DNS:localhost,IP:127.0.0.1,IP:$host" 2>/dev/null
  hash="$("${OPENSSL:-openssl}" x509 -in "$out/host/cert.pem" -outform DER | "${OPENSSL:-openssl}" dgst -sha256 | awk '{print $NF}')"
  "$bin/series-server" --port "$SERVER_PORT" --series "$sbnd" --raw-quic --cert-pem "$out/host/cert.pem" --key-pem "$out/host/key.pem" \
    >"$out/host/server.out" 2>"$out/host/server.log" &
  SERVED=$!
  until grep -q '^cert_sha256=' "$out/host/server.out"; do kill -0 "$SERVED" || { cat "$out/host/server.log"; return 1; }; sleep 0.2; done
  visit_json "$metadata" "https://$host:$SERVER_PORT/" "$hash" >"$out/visit.json"
}

#   visit_json METADATA.json URL CERT_SHA256     the visit.json of a server already running, on stdout
visit_json() {
  python3 - "$@" <<'PY'
import json, sys
print(json.dumps({"url": sys.argv[2], "cert": sys.argv[3], "metadata": json.load(open(sys.argv[1]))}))
PY
}
