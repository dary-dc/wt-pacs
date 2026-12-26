#!/usr/bin/env bash
# `cubic-classify-bound` against `cubic-restart` through lab/scripts/link_impair.py: a saturating fill per cell, the
# arms interleaved in a seeded order. Protocol and reading: docs/transport/evidence/candidate-on-a-relay.md.
#
#   lab/candidate-relay/run.sh OUT.tsv [ROUNDS] [SEED]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

OUT="$1"
ROUNDS="${2:-3}"
SEED="${3:-1}"
RTT=50           # ms, round trip
RATE=20000       # kbit/s
QUEUE=50         # packets, tail drop
DWELL="${DWELL:-30000}"     # ms of fill read per run
FRAMES=300
KB=64
CELLS=(0 0.1 1 3)   # % iid loss, each direction
ARMS=(cubic-restart cubic-classify-bound)
T="$(mktemp -d)"
PIDS=()
cleanup() { for p in "${PIDS[@]:-}"; do kill "$p" 2>/dev/null || true; done; rm -rf "$T"; }
trap cleanup EXIT

cargo build -q -p series-server -p pack-series --features series-server/lab-levers
(cd lab && cargo build -q -p window-harness)
BIN="${CARGO_TARGET_DIR:-target}/debug"
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$T/key.pem" \
  -out "$T/cert.pem" -days 2 -nodes -subj '/CN=localhost' \
  -addext 'basicConstraints=critical,CA:FALSE' -addext 'keyUsage=critical,digitalSignature' \
  -addext 'extendedKeyUsage=serverAuth' -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1' 2>/dev/null
mkdir -p "$T/frames"
for i in $(seq 0 $((FRAMES - 1))); do
  head -c $((KB * 1024)) /dev/urandom > "$T/frames/$(printf '%03d' "$i").htj2k"
done
echo "{\"frameCount\": $FRAMES}" > "$T/metadata.json"
"$BIN/pack-series" --metadata "$T/metadata.json" --frames "$T/frames" --output "$T/series.sbnd" >/dev/null

SRV=$((36000 + RANDOM % 2000))
IN=$((34000 + RANDOM % 2000))

one() {  # round loss arm
  local round="$1" loss="$2" arm="$3"
  RUST_LOG=series_server=info "$BIN/series-server" --port "$SRV" --series "$T/series.sbnd" \
    --cert-pem "$T/cert.pem" --key-pem "$T/key.pem" --congestion "$arm" > "$T/server.log" 2>&1 &
  local server=$!
  PIDS+=("$server")
  for _ in $(seq 100); do grep -q "wt_url=" "$T/server.log" && break; sleep 0.1; done
  python3 lab/scripts/link_impair.py --udp "$IN:$SRV" --delay-ms $((RTT / 2)) --rate-kbit "$RATE" \
    --queue-pkts "$QUEUE" --loss "$loss" --seed $((SEED * 1000 + round)) > "$T/relay.log" 2>&1 &
  local relay=$!
  PIDS+=("$relay")
  for _ in $(seq 50); do grep -q READY "$T/relay.log" && break; sleep 0.1; done
  local fill_bytes
  fill_bytes=$("$BIN/window-harness" --url "https://127.0.0.1:$IN/" --mode saturate --depth 8 --read-bps 0 \
    --frame-count "$FRAMES" --fill-dwell-ms "$DWELL" --timeout-ms $((DWELL * 4)) 2>/dev/null \
    | sed -n 's/^fill_bytes=//p')
  sleep 0.5
  kill -TERM "$relay" 2>/dev/null || true
  sleep 0.5
  kill "$server" 2>/dev/null || true
  wait "$server" "$relay" 2>/dev/null || true
  local sojourn path
  sojourn=$(grep -o 'flow client .*sojourn p50 [0-9.]* p99 [0-9.]*' "$T/relay.log" | tail -1 \
    | sed 's/.*sojourn p50 \([0-9.]*\) p99 \([0-9.]*\).*/\1\t\2/')
  path=$(sed 's/\x1b\[[0-9;]*m//g' "$T/server.log" | grep -o 'session path .*' | tail -1 \
    | grep -o 'sent=[0-9]* lost=[0-9]* congestion_events=[0-9]*' | tr ' ' '\t')
  printf '%s\t%s\t%s\t%s\t%.2f\t%s\t%s\n' "$round" "$loss" "$arm" "${fill_bytes:-0}" \
    "$(echo "${fill_bytes:-0} * 8 / $DWELL / 1000" | bc -l)" "${sojourn:-	}" "${path:-		}" >> "$OUT"
}

printf 'round\tloss_pct\tarm\tfill_bytes\tmbit_s\tsojourn_p50_ms\tsojourn_p99_ms\tsent\tlost\tcongestion_events\n' > "$OUT"
for round in $(seq 1 "$ROUNDS"); do
  for loss in $(python3 -c "import random,sys; r=random.Random($SEED*100+$round); c=sys.argv[1:]; r.shuffle(c); print(*c)" "${CELLS[@]}"); do
    for arm in $(python3 -c "import random,sys; r=random.Random($SEED*100+$round+$loss); c=sys.argv[1:]; r.shuffle(c); print(*c)" "${ARMS[@]}"); do
      one "$round" "$loss" "$arm"
      tail -1 "$OUT"
    done
  done
done
