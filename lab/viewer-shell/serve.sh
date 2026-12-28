# The host's side of every visit, sourced by ios/run.sh and android/run.sh: the series' server under --raw-quic, the
# loopback relay before it on RELAY_PORT, and SITE, the tree the shell serves on its own scheme.
#   serve SERIES.sbnd METADATA.json OUT     sets SITE and SERVED (pids); needs series-server and loopback-relay built
#   site METADATA.json OUT                  the page's tree alone (dev-server.py's), SITE=OUT; the caller writes wt/
# LINK names the page's link to the frames: ws (the loopback WebSocket), scheme or port (the `app` client, no socket:
# docs/native/evidence/viewer-without-socket.md), or fallback (the `ts` client to the server: viewer-in-app-shell.md
# §The fallback form). SERVER_HOST (127.0.0.1 unless set): the server as the device dials it, the transport file's wt_url.
RELAY_PORT=47100
SERVER_PORT=4433

serve() {
  local sbnd=$1 metadata=$2 out=$3 bin="${CARGO_TARGET_DIR:-$ROOT/target}/release" hash fallback=()
  # The page's origin is the Android shell's (MainActivity.ORIGIN), not the host it dials.
  [[ ${LINK:-ws} == fallback ]] && fallback=(--websocket --allow-origin http://127.0.0.1:47200)
  mkdir -p "$out"
  # CERT, a folder with cert.pem and key.pem: the certificate an APK built earlier names by its hash (LINK=fallback).
  if [[ -n ${CERT:-} ]]; then
    cp "$CERT/cert.pem" "$CERT/key.pem" "$out/"
  else
    "${OPENSSL:-openssl}" req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$out/key.pem" -out "$out/cert.pem" \
      -days 2 -nodes -subj '/CN=localhost' -addext 'basicConstraints=critical,CA:FALSE' \
      -addext 'keyUsage=critical,digitalSignature' -addext 'extendedKeyUsage=serverAuth' \
      -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1' 2>/dev/null
  fi
  hash="$("${OPENSSL:-openssl}" x509 -in "$out/cert.pem" -outform DER | "${OPENSSL:-openssl}" dgst -sha256 | awk '{print $NF}')"
  SERVED=(0)
  start_server "$bin/series-server" "$sbnd" "$out" server ${fallback[@]+"${fallback[@]}"}
  "$bin/loopback-relay" --server "https://127.0.0.1:$SERVER_PORT/" --cert-sha256 "$hash" --listen "127.0.0.1:$RELAY_PORT" \
    >"$out/relay.out" 2>"$out/relay.log" &
  SERVED+=($!)
  until grep -q '^ws_url=' "$out/relay.out"; do kill -0 "${SERVED[1]}" || { cat "$out/relay.log"; return 1; }; sleep 0.2; done

  site "$metadata" "$out/site"
  local client=ws url="ws://127.0.0.1:$RELAY_PORT/" wt_host=${SERVER_HOST:-127.0.0.1}
  case "${LINK:-ws}" in
    scheme) client=app url=viewer://app/carrier ;;
    port) client=app url=port: ;;
    fallback) client=ts url="wss://$wt_host:$SERVER_PORT/" ;;
  esac
  printf '{"wt_url": "https://%s:%s/", "cert_sha256": "%s", "client": "%s", "ws_url": "%s"}\n' \
    "$wt_host" "$SERVER_PORT" "$hash" "$client" "$url" >"$SITE/wt/dev-transport.json"
}

# start_server BIN SERIES.sbnd OUT NAME [ARG...]: BIN on SERVER_PORT with OUT's certificate, logs to OUT/NAME.out and
# NAME.log, its pid as SERVED[0] once it is ready.
start_server() {
  local bin=$1 sbnd=$2 out=$3 name=$4
  shift 4
  NO_COLOR=1 "$bin" --port "$SERVER_PORT" --series "$sbnd" --raw-quic --cert-pem "$out/cert.pem" --key-pem "$out/key.pem" "$@" \
    >"$out/$name.out" 2>"$out/$name.log" &
  SERVED[0]=$!
  until grep -q '^cert_sha256=' "$out/$name.out"; do kill -0 "${SERVED[0]}" || { cat "$out/$name.log"; return 1; }; sleep 0.2; done
}

site() {
  SITE=$2
  rm -rf "$SITE" && mkdir -p "$SITE/series" "$SITE/wt"
  { git -C "$ROOT" ls-files client lab/viewer lab/frame-clock lab/link-total-cost | grep -E '\.(js|html|css|wasm|sha256)$' \
      | grep -vE '^client/(contract|native)/|\.test\.'
    for f in ws-session app-session; do [[ ! -f $ROOT/client/transport/ts/dist/$f.js ]] || echo "client/transport/ts/dist/$f.js"; done; } \
    | tar -C "$ROOT" -cf - -T - | tar -C "$SITE" -xf -
  cp "$1" "$SITE/series/metadata"
}

# The device's TCP sockets on the page's port 47200 (B860) as JSON: docs/native/evidence/viewer-in-tauri.md §Where the start stops.
sockets() {
  adb shell cat /proc/net/tcp /proc/net/tcp6 2>/dev/null \
    | python3 -I -c 'import json, sys; print(json.dumps([l.split()[1:5] for l in sys.stdin if ":B860 " in l]))' || echo null
}
