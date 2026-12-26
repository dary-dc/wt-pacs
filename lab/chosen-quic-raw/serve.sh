# The runner's side of a visit, sourced by run-android.sh and run-ios.sh: two servers of the series with --raw-quic and
# OUT/visit.json (the address, each certificate's PEM and SHA-256, the frame count, the asks' seeded order).
#   serve SERIES.sbnd OUT HOST SEED     sets SERVED (the pids); HOST is the address the app dials
# product: server/scripts/gen_dev_cert.sh's profile on 4433; rooted: the same without keyUsage on 4434; other: not served.
PRODUCT_PORT=4433
ROOTED_PORT=4434

certificate() {
  local name=$1 host=$2 usage=()
  [[ $name == product ]] && usage=(-addext 'keyUsage=critical,digitalSignature')
  "${OPENSSL:-openssl}" req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$OUT_HOST/$name-key.pem" \
    -out "$OUT_HOST/$name.pem" -days 2 -nodes -subj '/CN=localhost' -addext 'basicConstraints=critical,CA:FALSE' \
    ${usage[@]+"${usage[@]}"} -addext 'extendedKeyUsage=serverAuth' -addext "subjectAltName=DNS:localhost,IP:127.0.0.1,IP:$host" 2>/dev/null
}

serve() {
  local sbnd=$1 out=$2 host=$3 seed=$4 bin="${CARGO_TARGET_DIR:-$ROOT/target}/release" name port
  OUT_HOST="$out/host"
  mkdir -p "$OUT_HOST"
  SERVED=()
  for name in product rooted other; do certificate "$name" "$host"; done
  for name in product rooted; do
    port=$PRODUCT_PORT
    [[ $name == product ]] || port=$ROOTED_PORT
    "$bin/series-server" --port "$port" --raw-quic --series "$sbnd" --cert-pem "$OUT_HOST/$name.pem" \
      --key-pem "$OUT_HOST/$name-key.pem" >"$OUT_HOST/$name.out" 2>"$OUT_HOST/$name.log" &
    SERVED+=($!)
    until grep -q '^cert_sha256=' "$OUT_HOST/$name.out"; do kill -0 "$!" || { cat "$OUT_HOST/$name.log"; return 1; }; sleep 0.2; done
  done
  python3 - "$sbnd" "$host" "$seed" "$OUT_HOST" "$PRODUCT_PORT" "$ROOTED_PORT" >"$out/visit.json" <<'PY'
import hashlib, json, random, ssl, struct, sys
sbnd, host, seed, certs, product, rooted = sys.argv[1:]
count = struct.unpack_from("<I", open(sbnd, "rb").read(16), 12)[0]
order = list(range(count))
random.Random(int(seed)).shuffle(order)
def server(name, port):
    pem = open(f"{certs}/{name}.pem").read()
    return {"port": port, "pem": pem, "sha256": hashlib.sha256(ssl.PEM_cert_to_DER_cert(pem)).hexdigest()}
servers = {"product": server("product", int(product)), "rooted": server("rooted", int(rooted)), "other": server("other", 0)}
for name in ("product", "rooted"):
    banner = open(f"{certs}/{name}.out").read()
    assert f"cert_sha256={servers[name]['sha256']}" in banner, f"{name}: the banner's hash is not the PEM's"
print(json.dumps({"ip": host, "server_name": "localhost", "count": count, "order": order, "servers": servers}))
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
