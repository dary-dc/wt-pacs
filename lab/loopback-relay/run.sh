#!/usr/bin/env bash
# Every link cell of docs/native/evidence/relayed-page-cost.md, rows to $OUT_DIR/rows.jsonl.
#   lab/loopback-relay/run.sh OUT_DIR [ROUNDS] [CELLS...]   a cell is RATE_KBIT:ONE_WAY_MS:LOSS_PERCENT
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
source client/contract/browser_env.sh
require_browser
OUT_DIR="$(realpath -m "$1")"; ROUNDS="${2:-12}"
CELLS=("${@:3}")
[[ ${#CELLS[@]} -gt 0 ]] || CELLS=(50000:20:0 200000:20:0 50000:20:1 200000:20:1)
FRAMES=128 ASKS=20
mkdir -p "$OUT_DIR"

bash client/transport/ts/build.sh >/dev/null
cargo build --release -q -p series-server
(cd lab && cargo build --release -q -p loopback-relay)
BIN="${CARGO_TARGET_DIR:-target}/release"
T="$(mktemp -d -t loopbackrelay.XXXXXX)"
PIDS=()
trap 'kill "${PIDS[@]}" 2>/dev/null || true' EXIT

# The frame of local-link-cost.md §1, 262 144 B, and its 34 MB fill: 128 of them.
OUT_ROOT="$T" NAME=loopback_relay BYTES=262144 FRAMES=$FRAMES lab/scripts/gen_live_cell_fixture.sh >/dev/null
make_test_cert "$T"
SPORT=$((30000 + RANDOM % 10000))
"$BIN/series-server" --port "$SPORT" --series "$T/loopback_relay/loopback_relay.sbnd" --raw-quic \
  --cert-pem "$T/cert.pem" --key-pem "$T/key.pem" > "$OUT_DIR/server.log" 2>&1 &
PIDS+=($!)
start_static "$T/static.log"
PIDS+=("$STATIC")
sleep 1

for cell in "${CELLS[@]}"; do
  IFS=: read -r rate delay loss <<<"$cell"
  LPORT=$((40000 + RANDOM % 10000)) CPORT=$((50000 + RANDOM % 10000))
  python3 lab/scripts/link_impair.py --udp "$LPORT:$SPORT" --rate-kbit "$rate" --delay-ms "$delay" --loss "$loss" \
    --queue-ms $((2 * delay)) --self-timing --control-port "$CPORT" > "$OUT_DIR/link-${cell//:/-}.log" 2>&1 &
  LINK=$!
  until grep -q READY "$OUT_DIR/link-${cell//:/-}.log"; do sleep 0.1; done
  "$BIN/loopback-relay" --server "https://127.0.0.1:$LPORT/" --cert-sha256 "$CERT_HASH" > "$T/relay.out" 2> "$OUT_DIR/relay-$cell.log" &
  RELAY=$!
  until grep -q ws_url= "$T/relay.out"; do sleep 0.1; done
  BASE="http://127.0.0.1:$PORT" WT_URL="https://127.0.0.1:$LPORT/" CERT_SHA256="$CERT_HASH" \
    WS_URL="$(sed -n 's/^ws_url=//p' "$T/relay.out")" OUT="$OUT_DIR/rows.jsonl" CELL="$cell" ROUNDS="$ROUNDS" \
    FRAMES=$FRAMES ASKS=$ASKS node lab/loopback-relay/run.mjs
  echo "$cell relay_cpu $(ps -o cputimes= -p "$RELAY")" >> "$OUT_DIR/cpu.txt"
  kill "$RELAY"
  python3 -c "import socket; socket.socket(socket.AF_INET, socket.SOCK_DGRAM).sendto(b'quit', ('127.0.0.1', $CPORT))"
  wait "$LINK" || true
done
