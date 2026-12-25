#!/usr/bin/env bash
# Round trips to a frame over `wt-pacs/1` for each server build in ARMS_DIR, through link_impair.py's set delay:
# a new reader, one that dialled before, and that one on a crowded server, for three frame sizes. Each round runs
# every arm in a seeded order, each arm's cells in a seeded order, each arm on a fresh server process.
# The protocol and the reading: docs/transport/evidence/zero-rtt-server-cost.md.
#
# usage: lab/scripts/zero_rtt_cells.sh ARMS_DIR OUT_DIR [ROUNDS] [RTT_MS]   CELLS="used:2 ..." picks cells; LOGS=1 keeps the server logs
#   ARMS_DIR holds series-server-<arm> binaries and pack-series.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
ARMS_DIR="$1" OUT="$2" ROUNDS="${3:-5}" RTT="${4:-100}"
SEED="${SEED:-20261225}"
SIZES="2000 12000 262144"
mkdir -p "$OUT"
T="$(mktemp -d)"
SERVER_PID="" RELAY_PID=""
kill_ours() { [[ -n "$1" ]] && grep -qa "$2" "/proc/$1/cmdline" 2>/dev/null && kill "$1" 2>/dev/null; }
stop() { kill_ours "$RELAY_PID" link_impair || true; kill_ours "$SERVER_PID" series-server || true; sleep 0.3; }
trap 'stop; rm -rf "$T"' EXIT

(cd lab && cargo build -q --release -p window-harness --bin zero_rtt)
PROBE="${CARGO_TARGET_DIR:-target}/release/zero_rtt"
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$T/key.pem" \
  -out "$T/cert.pem" -days 2 -nodes -subj '/CN=localhost' \
  -addext 'basicConstraints=critical,CA:FALSE' -addext 'keyUsage=critical,digitalSignature' \
  -addext 'extendedKeyUsage=serverAuth' -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1' 2>/dev/null
mkdir -p "$T/frames"
i=0
for size in $SIZES; do head -c "$size" /dev/urandom > "$T/frames/$(printf '%03d' $i).htj2k"; i=$((i + 1)); done
echo "{\"frameCount\": $i}" > "$T/meta.json"
"$ARMS_DIR/pack-series" --metadata "$T/meta.json" --frames "$T/frames" --output "$T/series.sbnd" >/dev/null

SRV=$((36000 + RANDOM % 2000)) IN=$((34000 + RANDOM % 2000))
ARMS=$(cd "$ARMS_DIR" && ls series-server-* | sed 's/^series-server-//')
for round in $(seq 1 "$ROUNDS"); do
  for arm in $(python3 -c "import random,sys; a=sys.argv[2:]; random.Random(sys.argv[1]).shuffle(a); print(*a)" "$SEED$round" $ARMS); do
    : > "$T/server.log"
    "$ARMS_DIR/series-server-$arm" --port "$SRV" --series "$T/series.sbnd" --raw-quic \
      --cert-pem "$T/cert.pem" --key-pem "$T/key.pem" > "$T/server.log" 2>&1 &
    SERVER_PID=$!
    for _ in $(seq 100); do grep -q "cert_sha256=" "$T/server.log" && break; sleep 0.1; done
    HASH=$(sed -n 's/^cert_sha256=//p' "$T/server.log")
    python3 lab/scripts/link_impair.py --udp "$IN:$SRV" --delay-ms "$((RTT / 2))" --queue-pkts 100000 > "$T/relay.log" 2>&1 &
    RELAY_PID=$!
    for _ in $(seq 50); do grep -q READY "$T/relay.log" && break; sleep 0.1; done
    CELLS="${CELLS:-$(for c in new used crowded; do for f in 0 1 2; do echo "$c:$f"; done; done)}"
    for cf in $(python3 -c "import random,sys; a=sys.argv[2:]; random.Random(sys.argv[1]).shuffle(a); print(*a)" "$SEED$round$arm" $CELLS); do
      line=$("$PROBE" --url "https://127.0.0.1:$IN/" --cert-sha256 "$HASH" --rtt-ms "$RTT" \
        --cell "${cf%%:*}" --frame "${cf#*:}" 2>&1) || line="{\"failed\": $(python3 -c 'import json,sys; print(json.dumps(sys.argv[1][:300]))' "$line"), \"cell\": \"${cf%%:*}\", \"frame\": ${cf#*:}}"
      python3 -c "import json,sys; r=json.loads(sys.argv[1]); r.update(arm=sys.argv[2], round=int(sys.argv[3])); print(json.dumps(r))" \
        "$line" "$arm" "$round" >> "$OUT/rows.jsonl"
      sleep 1
    done
    stop
    if [[ -n "${LOGS:-}" ]]; then cp "$T/server.log" "$OUT/server-$round-$arm.log"; fi
  done
done
echo "rows: $OUT/rows.jsonl"
