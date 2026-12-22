#!/usr/bin/env bash
# handover.py's dry run on one host: two rebinds under a live session (the server sees it move), a cut (it dies and is
# re-dialled), then a rebind and a cut in one round (moved, then died); the verdicts printed.
# docs/transport/evidence/connection-migration.md §5
#
#   lab/session-survival/handover_dry.sh [rounds] [out-dir]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
ROUNDS="${1:-2}"
OUT="${2:-$(mktemp -d)}"
mkdir -p "$OUT"
T="$(mktemp -d)"
PIDS=()
CFG=client/dev-transport.json
[[ -f $CFG ]] && cp "$CFG" "$T/cfg.bak"
cleanup() {
  for p in "${PIDS[@]:-}"; do kill "$p" 2>/dev/null || true; done
  if [[ -f $T/cfg.bak ]]; then cp "$T/cfg.bak" "$CFG"; else rm -f "$CFG"; fi
  rm -rf "$T"
}
trap cleanup EXIT
trap "exit 143" TERM INT

cargo build -q --release -p series-server --features telemetry
cargo build -q -p pack-series
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$T/key.pem" \
  -out "$T/cert.pem" -days 2 -nodes -subj '/CN=localhost' \
  -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1' 2>/dev/null
HASH=$(openssl x509 -in "$T/cert.pem" -outform DER | openssl dgst -sha256 | awk '{print $2}')
mkdir -p "$T/frames"
for i in $(seq 0 39); do head -c 102400 /dev/urandom > "$T/frames/$(printf '%03d' "$i").htj2k"; done
echo '{"frameCount": 40}' > "$T/m.json"
target/debug/pack-series --metadata "$T/m.json" --frames "$T/frames" --output "$T/series.sbnd" >/dev/null

SRV=$((30000 + RANDOM % 5000)) IN=$((35000 + RANDOM % 5000)) CTRL=$((40000 + RANDOM % 5000))
HTTP=$((45000 + RANDOM % 5000))
WTPACS_PATH_TELEMETRY=1 WTPACS_PATH_TELEMETRY_MS=200 WTPACS_PATH_TELEMETRY_PATH="$OUT/path.jsonl" \
  target/release/series-server --port "$SRV" --bind 127.0.0.1 --series "$T/series.sbnd" \
  --cert-pem "$T/cert.pem" --key-pem "$T/key.pem" > "$OUT/server.log" 2>&1 &
PIDS+=("$!")
python3 lab/scripts/link_impair.py --udp "$IN:$SRV" --control-port "$CTRL" --rate-kbit 20000 --queue-pkts 200 \
  > "$OUT/relay.log" 2>&1 &
PIDS+=("$!")
python3 server/dev-server.py --port "$HTTP" --transport "$CFG" > /dev/null 2>&1 &
PIDS+=("$!")
echo "{\"wt_url\": \"https://127.0.0.1:$IN/\", \"cert_sha256\": \"$HASH\"}" > "$CFG"
sleep 2

run() { NODE_PATH="${NODE_PATH:-$(npm root -g)}" node lab/session-survival/handover_dry.mjs --base "http://127.0.0.1:$HTTP" \
  --control "$CTRL" --rounds "$ROUNDS" --out "$OUT/rows.jsonl" ${DRY_ARGS:-} "$@"; }
run --events rebind,rebind --at 3,6
run --events cut --at 3
run --events rebind,cut --at 3,6
python3 lab/session-survival/handover.py summary "$OUT/rows.jsonl" "$OUT/path.jsonl"
echo "rows in $OUT"
