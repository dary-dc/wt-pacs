#!/usr/bin/env bash
# One run: the server, the static host, a relay per try; rows appended to OUT as they land.
# docs/client/evidence/a-run-waiting-on-a-dial.md
#
#   lab/redial-fill-once/cells.sh OUT ROUNDS SEED [REL_COMMIT]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
OUT="${1:?out}" ROUNDS="${2:?rounds}" SEED="${3:?seed}" REL="${4:-origin/claude/release-v0}"
IDLE=1500 BYTES=100000
T="$(mktemp -d)"
PIDS=()
CFG=client/dev-transport.json
RELJS=client/transport/downloader.rel.js
[[ -f $CFG ]] && cp "$CFG" "$T/cfg.bak"
cleanup() {
  for p in "${PIDS[@]:-}"; do kill "$p" 2>/dev/null || true; done
  if [[ -f $T/cfg.bak ]]; then cp "$T/cfg.bak" "$CFG"; else rm -f "$CFG"; fi
  rm -f "$RELJS"
  rm -rf "$T"
}
trap cleanup EXIT
trap "exit 143" TERM INT

git show "$REL:client/transport/downloader.js" > "$RELJS"
cargo build -q --release -p series-server
cargo build -q -p pack-series
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$T/key.pem" \
  -out "$T/cert.pem" -days 2 -nodes -subj '/CN=localhost' \
  -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1' 2>/dev/null
HASH=$(openssl x509 -in "$T/cert.pem" -outform DER | openssl dgst -sha256 | awk '{print $2}')
mkdir -p "$T/frames"
# Random bytes: the server sends a frame as stored.
for i in $(seq 0 95); do head -c "$BYTES" /dev/urandom > "$T/frames/$(printf %03d "$i").htj2k"; done
echo '{"frameCount": 96}' > "$T/m.json"
target/debug/pack-series --metadata "$T/m.json" --frames "$T/frames" --output "$T/series.sbnd" >/dev/null

SRV=$((30000 + RANDOM % 5000)) IN=$((35000 + RANDOM % 5000)) HTTP=$((45000 + RANDOM % 5000))
target/release/series-server --port "$SRV" --bind 127.0.0.1 --series "$T/series.sbnd" \
  --cert-pem "$T/cert.pem" --key-pem "$T/key.pem" --max-idle-timeout-ms "$IDLE" > "$T/server.log" 2>&1 &
PIDS+=("$!")
python3 server/dev-server.py --port "$HTTP" > /dev/null 2>&1 &
PIDS+=("$!")
echo "{\"wt_url\": \"https://127.0.0.1:$IN/\", \"cert_sha256\": \"$HASH\"}" > "$CFG"
sleep 2

NODE_PATH="${NODE_PATH:-$(npm root -g)}" node lab/redial-fill-once/run.mjs --out "$OUT" --rounds "$ROUNDS" --seed "$SEED" \
  --base "http://127.0.0.1:$HTTP" --server "$SRV" --relay "$IN" --idle "$IDLE" --bytes "$BYTES"
