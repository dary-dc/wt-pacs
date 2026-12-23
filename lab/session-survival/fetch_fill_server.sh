#!/usr/bin/env bash
# The phone cell's server: the product's series-server, telemetry and lab GET built in, serving one synthetic series on
# WebTransport and on its lab GET path until stopped. docs/transport/evidence/frames-over-http3.md §The phone cell
#
#   [CERT=<pem> KEY=<pem>] [BIND=127.0.0.1] [WT_PORT=4434] [GET_PORT=4443] [PACE_MS=500] [ORIGIN=http://localhost:8792] \
#     lab/session-survival/fetch_fill_server.sh <out-dir> <name the phone dials>
#
# Without CERT, a certificate made here: the page dials it by its hash and Chrome takes the GET path's by its key (spki.txt).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
NAME="${2:?the name the phone dials}"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT

cargo build -q --release -p series-server --features telemetry,lab-get
cargo build -q -p pack-series
HASH=
if [[ -z "${CERT:-}" ]]; then
  CERT="$OUT/cert.pem" KEY="$OUT/key.pem"
  openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$KEY" -out "$CERT" -days 2 -nodes \
    -subj '/CN=localhost' 2>/dev/null
  HASH=", \"cert_sha256\": \"$(openssl x509 -in "$CERT" -outform DER | openssl dgst -sha256 | awk '{print $2}')\""
  openssl x509 -in "$CERT" -pubkey -noout | openssl pkey -pubin -outform DER | openssl dgst -sha256 -binary | base64 \
    > "$OUT/spki.txt"
fi
mkdir -p "$T/frames"
for i in $(seq 0 59); do head -c 102400 /dev/urandom > "$T/frames/$(printf '%03d' "$i").htj2k"; done
echo '{"frameCount": 60}' > "$T/m.json"
target/debug/pack-series --metadata "$T/m.json" --frames "$T/frames" --output "$T/cell.sbnd" >/dev/null
python3 -c "import sys; from pathlib import Path; sys.path.insert(0, 'lab/host'); import h3; h3.content(['cell'], Path(sys.argv[1]), Path(sys.argv[2]))" "$T" "$T/www"
sha256sum "$T/cell.sbnd" | awk '{print $1}' > "$OUT/series.sha256"
echo "{\"wt_url\": \"https://$NAME:${WT_PORT:-4434}/\"$HASH}" > "$OUT/transport.json"
echo "https://$NAME:${GET_PORT:-4443}" > "$OUT/get-origin.txt"
echo "server clock at start: $(date +%s%3N)" > "$OUT/server-clock.txt"
WTPACS_PATH_TELEMETRY=1 WTPACS_PATH_TELEMETRY_MS=200 WTPACS_PATH_TELEMETRY_PATH="$OUT/path.jsonl" \
  target/release/series-server --port "${WT_PORT:-4434}" --bind "${BIND:-127.0.0.1}" \
  --allow-origin "${ORIGIN:-http://localhost:8792}" --series "$T/cell.sbnd" --cert-pem "$CERT" --key-pem "$KEY" \
  --lab-get-port "${GET_PORT:-4443}" --lab-get-root "$T/www" --lab-get-pace-ms "${PACE_MS:-500}" \
  --lab-get-rows "$OUT/lab-get.jsonl" > "$OUT/server.log" 2>&1
