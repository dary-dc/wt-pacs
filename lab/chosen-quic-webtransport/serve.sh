# The runner's side of a visit, sourced by run-android.sh and run-ios.sh: the series' server as it ships (WebTransport, no
# --raw-quic) and OUT/visit.json (its URL, its banner's cert_sha256, the frame count, the asks' seeded order).
#   serve SERIES.sbnd OUT HOST SEED     sets SERVED (its pid); HOST is the address the app dials
SERVER_PORT=4433

serve() {
  local sbnd=$1 out=$2 host=$3 seed=$4 bin="${CARGO_TARGET_DIR:-$ROOT/target}/release"
  mkdir -p "$out/host"
  "${OPENSSL:-openssl}" req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$out/host/key.pem" -out "$out/host/cert.pem" \
    -days 2 -nodes -subj '/CN=localhost' -addext 'basicConstraints=critical,CA:FALSE' \
    -addext 'keyUsage=critical,digitalSignature' -addext 'extendedKeyUsage=serverAuth' \
    -addext "subjectAltName=DNS:localhost,IP:127.0.0.1,IP:$host" 2>/dev/null
  "$bin/series-server" --port "$SERVER_PORT" --series "$sbnd" --cert-pem "$out/host/cert.pem" --key-pem "$out/host/key.pem" \
    >"$out/host/server.out" 2>"$out/host/server.log" &
  SERVED=$!
  until grep -q '^cert_sha256=' "$out/host/server.out"; do kill -0 "$SERVED" || { cat "$out/host/server.log"; return 1; }; sleep 0.2; done
  python3 - "$sbnd" "https://$host:$SERVER_PORT/" "$(sed -n 's/^cert_sha256=//p' "$out/host/server.out")" "$seed" >"$out/visit.json" <<'PY'
import json, random, struct, sys
count = struct.unpack_from("<I", open(sys.argv[1], "rb").read(16), 12)[0]
order = list(range(count))
random.Random(int(sys.argv[4])).shuffle(order)
print(json.dumps({"url": sys.argv[2], "cert": sys.argv[3], "count": count, "order": order}))
PY
}

# The arms of each round in a seeded order, one "<round>-<arm>" a line.
visits() {
  python3 - "$1" "$2" "${@:3}" <<'PY'
import random, sys
rng, rounds, arms = random.Random(int(sys.argv[1])), int(sys.argv[2]), sys.argv[3:]
for r in range(1, rounds + 1):
    for arm in rng.sample(arms, len(arms)):
        print(f"{r}-{arm}")
PY
}
