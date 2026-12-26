#!/usr/bin/env bash
# client/contract/ask-during-fill.html N times on run_wire.sh's server and series, one row per run in run/rows.jsonl:
# the page's log and the server's session lines of that run. docs/client/evidence/fill-stops-after-ask.md
# usage: run.sh [N] [CLIENT...], each run driving the clients in their order
set -euo pipefail
N=${1:-200}
CLIENTS=("${@:2}")
[[ ${#CLIENTS[@]} -gt 0 ]] || CLIENTS=(downloader)
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="$ROOT/lab/ask-during-fill-loop/run"
cd "$ROOT"
source client/contract/browser_env.sh
require_browser

cargo build -q -p series-server -p pack-series --features series-server/lab-levers
BIN="${CARGO_TARGET_DIR:-target}/debug"
T="$(mktemp -d)"
SERVER=""
STATIC=""
trap 'kill "$SERVER" "$STATIC" 2>/dev/null || true; rm -rf "$T"' EXIT

make_test_cert "$T"
export WTPACS_TRUST_SPKI="$(openssl x509 -in "$T/cert.pem" -pubkey -noout | openssl pkey -pubin -outform DER |
  openssl dgst -sha256 -binary | base64)"
mkdir -p "$T/frames" "$OUT"
for i in $(seq 0 199); do head -c 262144 /dev/urandom > "$T/frames/$(printf '%03d' "$i").htj2k"; done
echo '{"frameCount": 200}' > "$T/metadata.json"
"$BIN/pack-series" --metadata "$T/metadata.json" --frames "$T/frames" --output "$T/series.sbnd" >/dev/null

WT_PORT=$((30000 + RANDOM % 20000))
NO_COLOR=1 "$BIN/series-server" --port "$WT_PORT" --series "$T/series.sbnd" --cert-pem "$T/cert.pem" --key-pem "$T/key.pem" \
  --send-window-bytes 2000000 --websocket > "$T/server.log" 2>&1 &
SERVER=$!
for _ in $(seq 50); do grep -q "wt_url=" "$T/server.log" && break; sleep 0.1; done
start_static "$T/static.log"

WT="wt=https://127.0.0.1:$WT_PORT/&hash=$CERT_HASH"
: > "$OUT/rows.jsonl"
red=0
for k in $(seq "$N"); do
  for client in "${CLIENTS[@]}"; do
    from=$(wc -l < "$T/server.log")
    rc=0
    page=$(node client/contract/drive_page.cjs "http://127.0.0.1:$PORT/client/contract/ask-during-fill.html?client=$client&$WT" 2>/dev/null) || rc=$?
    sleep 0.2
    [[ $rc -eq 0 ]] || { red=$((red + 1)); echo "red: run $k $client"; }
    tail -n +"$((from + 1))" "$T/server.log" | { grep "session " || true; } | sed 's/\x1b\[[0-9;]*m//g' |
      jq -cRn --argjson run "$k" --argjson rc "$rc" --arg client "$client" --arg page "$page" \
        '{run: $run, client: $client, red: ($rc != 0), page: ($page | split("\n") | map(select(length > 0))), server: [inputs]}' >> "$OUT/rows.jsonl"
  done
done
echo "ask-during-fill (${CLIENTS[*]}): red $red of $((N * ${#CLIENTS[@]}))"
