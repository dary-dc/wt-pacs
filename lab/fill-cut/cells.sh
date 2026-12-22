#!/usr/bin/env bash
# One run of the plan: the server, the static host and a relay per try; rows appended to OUT as they land.
# claude/fill-cut-cost:docs/transport/evidence/fill-cut-cost.md
#
#   lab/fill-cut/cells.sh OUT ROUNDS SEED [CELLS]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
OUT="${1:?out}" ROUNDS="${2:?rounds}" SEED="${3:?seed}" CELLS="${4:-10M-40,10M-80,50M-40,50M-80}"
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

cargo build -q --release -p series-server
cargo build -q -p pack-series
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$T/key.pem" \
  -out "$T/cert.pem" -days 2 -nodes -subj '/CN=localhost' \
  -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1' 2>/dev/null
HASH=$(openssl x509 -in "$T/cert.pem" -outform DER | openssl dgst -sha256 | awk '{print $2}')
mkdir -p "$T/frames"
# Frame 0 is the warm frame; 1 to 3 are plan.py's FRAMES. Random bytes: the server sends a frame as stored.
for f in 0:1000000 1:30000 2:262144 3:1000000; do head -c "${f#*:}" /dev/urandom > "$T/frames/00${f%%:*}.htj2k"; done
echo '{"frameCount": 4}' > "$T/m.json"
target/debug/pack-series --metadata "$T/m.json" --frames "$T/frames" --output "$T/series.sbnd" >/dev/null

SRV=$((30000 + RANDOM % 5000)) IN=$((35000 + RANDOM % 5000)) CTRL=$((40000 + RANDOM % 5000))
HTTP=$((45000 + RANDOM % 5000))
target/release/series-server --port "$SRV" --bind 127.0.0.1 --series "$T/series.sbnd" \
  --cert-pem "$T/cert.pem" --key-pem "$T/key.pem" > "$T/server.log" 2>&1 &
PIDS+=("$!")
python3 server/dev-server.py --port "$HTTP" > /dev/null 2>&1 &
PIDS+=("$!")
echo "{\"wt_url\": \"https://127.0.0.1:$IN/\", \"cert_sha256\": \"$HASH\"}" > "$CFG"
sleep 2

python3 lab/fill-cut/plan.py --rounds "$ROUNDS" --seed "$SEED" --cells "$CELLS" > "$T/plan.jsonl"
NODE_PATH="${NODE_PATH:-$(npm root -g)}" node lab/fill-cut/run.mjs --plan "$T/plan.jsonl" --out "$OUT" \
  --base "http://127.0.0.1:$HTTP" --server "$SRV" --relay "$IN" --control "$CTRL"
