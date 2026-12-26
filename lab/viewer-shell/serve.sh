# The host's side of every visit, sourced by ios/run.sh and android/run.sh: the series' server under --raw-quic, the
# loopback relay before it on RELAY_PORT, and SITE, the tree the shell serves on its own scheme.
#   serve SERIES.sbnd METADATA.json OUT     sets SITE and SERVED (pids); needs series-server and loopback-relay built
#   site METADATA.json OUT                  sets SITE alone, with no transport file (android/kit.sh)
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

  site "$metadata" "$out"
  mkdir -p "$SITE/wt"
  local client=ws url="ws://127.0.0.1:$RELAY_PORT/"
  case "${LINK:-ws}" in
    scheme) client=app url=viewer://app/carrier ;;
    port) client=app url=port: ;;
  esac
  printf '{"wt_url": "https://127.0.0.1:%s/", "cert_sha256": "%s", "client": "%s", "ws_url": "%s"}\n' \
    "$SERVER_PORT" "$hash" "$client" "$url" >"$SITE/wt/dev-transport.json"
}

# The page's files as the product's host serves them (server/dev-server.py) and its series' metadata.
site() {
  local metadata=$1 out=$2
  SITE="$out/site"
  rm -rf "$SITE" && mkdir -p "$SITE/series"
  { git -C "$ROOT" ls-files client lab/viewer lab/frame-clock | grep -E '\.(js|html|css|wasm|sha256)$' \
      | grep -vE '^client/(contract|native)/|\.test\.' && echo client/transport/ts/dist/ws-session.js \
      && echo client/transport/ts/dist/app-session.js; } \
    | tar -C "$ROOT" -cf - -T - | tar -C "$SITE" -xf -
  cp "$metadata" "$SITE/series/metadata"
}
