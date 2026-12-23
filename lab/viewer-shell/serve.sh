# The host's side of every visit, sourced by ios/run.sh and android/run.sh: the series' server under --raw-quic, the
# loopback relay before it on RELAY_PORT, and SITE, the tree the shell serves on its own scheme.
#   serve SERIES.sbnd METADATA.json OUT     sets SITE and SERVED (pids); needs series-server and loopback-relay built
# LINK names the page's link to the frames: ws (the loopback WebSocket), scheme or port (the `app` client, no socket:
# docs/native/evidence/viewer-without-socket.md).
RELAY_PORT=47100
SERVER_PORT=4433

serve() {
  local sbnd=$1 metadata=$2 out=$3 bin="${CARGO_TARGET_DIR:-$ROOT/target}/release" hash
  mkdir -p "$out"
  "${OPENSSL:-openssl}" req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$out/key.pem" -out "$out/cert.pem" \
    -days 2 -nodes -subj '/CN=localhost' -addext 'basicConstraints=critical,CA:FALSE' \
    -addext 'keyUsage=critical,digitalSignature' -addext 'extendedKeyUsage=serverAuth' \
    -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1' 2>/dev/null
  hash="$("${OPENSSL:-openssl}" x509 -in "$out/cert.pem" -outform DER | "${OPENSSL:-openssl}" dgst -sha256 | awk '{print $NF}')"
  NO_COLOR=1 "$bin/series-server" --port "$SERVER_PORT" --series "$sbnd" --raw-quic --cert-pem "$out/cert.pem" --key-pem "$out/key.pem" \
    >"$out/server.out" 2>"$out/server.log" &
  SERVED=($!)
  until grep -q '^cert_sha256=' "$out/server.out"; do kill -0 "${SERVED[0]}" || { cat "$out/server.log"; return 1; }; sleep 0.2; done
  "$bin/loopback-relay" --server "https://127.0.0.1:$SERVER_PORT/" --cert-sha256 "$hash" --listen "127.0.0.1:$RELAY_PORT" \
    >"$out/relay.out" 2>"$out/relay.log" &
  SERVED+=($!)
  until grep -q '^ws_url=' "$out/relay.out"; do kill -0 "${SERVED[1]}" || { cat "$out/relay.log"; return 1; }; sleep 0.2; done

  # The page's files as the product's host serves them (server/dev-server.py), its series and its transport file.
  SITE="$out/site"
  rm -rf "$SITE" && mkdir -p "$SITE/series" "$SITE/wt"
  { git -C "$ROOT" ls-files client lab/viewer lab/frame-clock | grep -E '\.(js|html|css|wasm|sha256)$' \
      | grep -vE '^client/(contract|native)/|\.test\.' && echo client/transport/ts/dist/ws-session.js \
      && echo client/transport/ts/dist/app-session.js; } \
    | tar -C "$ROOT" -cf - -T - | tar -C "$SITE" -xf -
  cp "$metadata" "$SITE/series/metadata"
  local client=ws url="ws://127.0.0.1:$RELAY_PORT/"
  case "${LINK:-ws}" in
    scheme) client=app url=viewer://app/carrier ;;
    port) client=app url=port: ;;
  esac
  printf '{"wt_url": "https://127.0.0.1:%s/", "cert_sha256": "%s", "client": "%s", "ws_url": "%s"}\n' \
    "$SERVER_PORT" "$hash" "$client" "$url" >"$SITE/wt/dev-transport.json"
}

# The page dialling the server itself, no relay (LINK=own: docs/native/evidence/viewer-over-its-own-webtransport.md):
#   serve_own SERIES.sbnd METADATA.json OUT HOST ORIGIN   sets SITE, SERVED, HASH and ROOT_PEM
# HOST is the server's address as the page dials it, ORIGIN the page's own; PRODUCT the tree the server and page come
# from (default ROOT). A test root signs the leaf, so the WebSocket's TLS has a root to trust; the page pins the leaf.
FALLBACK_PORT=4434
serve_own() {
  local sbnd=$1 metadata=$2 out=$3 host=$4 origin=$5 product="${PRODUCT:-$ROOT}" ssl="${OPENSSL:-openssl}"
  local bin="${CARGO_TARGET_DIR:-$product/target}/release"
  mkdir -p "$out"
  "$ssl" req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$out/root.key" -out "$out/root.pem" -days 2 -nodes \
    -subj '/CN=viewer-shell test root' -addext 'basicConstraints=critical,CA:TRUE' -addext 'keyUsage=critical,keyCertSign' 2>/dev/null
  "$ssl" req -new -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$out/key.pem" -out "$out/leaf.csr" -nodes \
    -subj '/CN=localhost' 2>/dev/null
  printf '%s\n' 'basicConstraints=critical,CA:FALSE' 'keyUsage=critical,digitalSignature' 'extendedKeyUsage=serverAuth' \
    'subjectAltName=DNS:localhost,IP:127.0.0.1,IP:10.0.2.2' >"$out/leaf.ext"
  "$ssl" x509 -req -in "$out/leaf.csr" -CA "$out/root.pem" -CAkey "$out/root.key" -CAcreateserial -days 2 \
    -extfile "$out/leaf.ext" -out "$out/leaf.pem" 2>/dev/null
  cat "$out/leaf.pem" "$out/root.pem" >"$out/cert.pem"
  HASH="$("$ssl" x509 -in "$out/leaf.pem" -outform DER | "$ssl" dgst -sha256 | awk '{print $NF}')"
  ROOT_PEM="$out/root.pem"
  NO_COLOR=1 "$bin/series-server" --port "$SERVER_PORT" --series "$sbnd" --websocket --allow-origin "$origin" \
    --cert-pem "$out/cert.pem" --key-pem "$out/key.pem" >"$out/server.out" 2>"$out/server.log" &
  SERVED=($!)
  until grep -q '^cert_sha256=' "$out/server.out"; do kill -0 "${SERVED[0]}" || { cat "$out/server.log"; return 1; }; sleep 0.2; done
  python3 -I "$ROOT/lab/viewer-shell/tcp_forward.py" "$FALLBACK_PORT" "$SERVER_PORT" 2>"$out/forward.log" &
  SERVED+=($!)

  SITE="$out/site"
  rm -rf "$SITE" && mkdir -p "$SITE/series" "$SITE/wt"
  { git -C "$product" ls-files client lab/viewer lab/frame-clock | grep -E '\.(js|html|css|wasm|sha256)$' \
      | grep -vE '^client/(contract|native)/|\.test\.' && echo client/transport/ts/dist/ws-session.js; } \
    | tar -C "$product" -cf - -T - | tar -C "$SITE" -xf -
  cp "$metadata" "$SITE/series/metadata"
  printf '{"wt_url": "https://%s:%s/", "cert_sha256": "%s", "client": "ts", "ws_url": "wss://%s:%s/"}\n' \
    "$host" "$SERVER_PORT" "$HASH" "$host" "$SERVER_PORT" >"$SITE/wt/dev-transport.json"
}

# The arms of LINK=own in a round's seeded order, and the query each adds to the page: the fallback's WebTransport
# dials a port no QUIC listens on, so the page's own fallback carries it to the forwarder.
own_arms() { python3 -I -c 'import random, sys; r = random.Random(20261223); a = []
for _ in range(int(sys.argv[1])): x = ["wt", "fallback"]; r.shuffle(x); a = x
print(*a)' "$1"; }
own_query() { [[ $1 == fallback ]] && echo "&wt=https://$2:$FALLBACK_PORT/&hash=$HASH" || true; }
