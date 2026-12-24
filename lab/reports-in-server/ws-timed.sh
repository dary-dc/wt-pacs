#!/usr/bin/env bash
# The WebSocket's first picture and fill, this checkout's page against two servers: A and A2 the parent's binary (A2 the noise
# floor), B this checkout's, its upgrade on hyper; interleaved by lab/order.mjs; headless Chromium over loopback, `?client=ws`.
# Rows: arm round fill_ms first_ms; a run that reports no times, VOID.
#   lab/reports-in-server/ws-timed.sh PARENT_SERIES_SERVER FRAMES ROUNDS > rows.tsv   docs/transport/evidence/websocket-upgrade-on-hyper.md
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PARENT=$(readlink -f "$1") FRAMES=$2 ROUNDS=$3
cd "$ROOT"
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$ROOT/target}" NODE_PATH="${NODE_PATH:-$(npm root -g)}"
T="$(mktemp -d)"
SERVER=""
trap 'kill $SERVER "$STATIC" 2>/dev/null || true; rm -rf "$T"' EXIT
mkdir "$T/frames"
d="$(cat client/contract/frames/grey-16.xxh3)" digests=""
for i in $(seq 0 $((FRAMES - 1))); do
  cp client/contract/frames/grey-16.j2c "$T/frames/$(printf %03d "$i").htj2k"
  digests+="${digests:+, }\"$d\""
done
cat >"$T/metadata.json" <<JSON
{"frameCount": $FRAMES, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
 "window": {"center": [30000], "width": [60000], "function": "LINEAR"},
 "digests": {"algorithm": "xxh3-64", "frames": [$digests]}}
JSON
"$CARGO_TARGET_DIR/release/pack-series" --metadata "$T/metadata.json" --frames "$T/frames" --output "$T/s.sbnd" >/dev/null
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$T/key.pem" -out "$T/cert.pem" -days 2 -nodes \
  -subj /CN=localhost -addext subjectAltName=DNS:localhost,IP:127.0.0.1 2>/dev/null
hash=$(openssl x509 -in "$T/cert.pem" -outform DER | openssl dgst -sha256 | awk '{print $2}')
# A WebSocket cannot pin a hash: Chromium is told to trust the key instead.
export CHROME_ARGS="--ignore-certificate-errors-spki-list=$(openssl x509 -in "$T/cert.pem" -pubkey -noout | openssl pkey -pubin -outform DER | openssl dgst -sha256 -binary | base64)"
python3 server/dev-server.py --port 0 --metadata "$T/metadata.json" --transport "$T/transport.json" >"$T/static.log" 2>&1 &
STATIC=$!
until grep -qo 'port=[0-9]*' "$T/static.log"; do sleep 0.1; done
PAGE="http://127.0.0.1:$(grep -o 'port=[0-9]*' "$T/static.log" | head -1 | cut -d= -f2)/?client=ws"

times() { sed -n 's/.*fill \([0-9]*\) ms, first exact on screen \([0-9]*\) ms.*/\1\t\2/p' | grep . || printf 'VOID\tVOID\n'; }
run() {
  local arm=$1 round=$2 bin=$CARGO_TARGET_DIR/release/series-server port out
  [[ $arm == B ]] || bin=$PARENT
  # A port free for UDP and TCP alike, since the WebSocket binds the QUIC port's number; a server that exits is started again.
  while :; do
    port=$(python3 -c 'import socket
while True:
    u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); u.bind(("127.0.0.1", 0)); p = u.getsockname()[1]
    try:
        socket.socket().bind(("127.0.0.1", p)); print(p); break
    except OSError: pass')
    : >"$T/server.log"
    "$bin" --port "$port" --bind 127.0.0.1 --series "$T/s.sbnd" --cert-pem "$T/cert.pem" --key-pem "$T/key.pem" --websocket >"$T/server.log" 2>&1 &
    SERVER=$!
    until grep -q transport= "$T/server.log" || ! kill -0 "$SERVER" 2>/dev/null; do sleep 0.05; done
    grep -q transport= "$T/server.log" && break
    echo "the $arm server did not start on $port: $(tail -n 1 "$T/server.log")" >&2
  done
  printf '{"wt_url": "https://127.0.0.1:%s/", "cert_sha256": "%s", "client": "ts"}\n' "$port" "$hash" >"$T/transport.json"
  out=$(node client/viewer/check.mjs --url "$PAGE" --decoder htj2k --client ws 2>&1 || true)
  # A run whose check failed anything, its page not on the WebSocket included, gives no times.
  { grep -q FAIL <<<"$out" && printf 'VOID\tVOID\n' || grep -m1 "^hosted" <<<"$out" | times; } | sed "s/^/$arm\t$round\t/"
  kill "$SERVER"; wait "$SERVER" 2>/dev/null || true
}
for round in $(seq 1 "$ROUNDS"); do
  order=$(node --input-type=module -e "import { order } from './lab/order.mjs'; console.log(order(['A', 'A2', 'B'], $round).join(' '))")
  for arm in $order; do run "$arm" "$round"; done
done
