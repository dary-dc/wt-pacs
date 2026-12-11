#!/usr/bin/env bash
# The admission bound's cost on an accepted session: cold_open's session and first-frame medians, the tip
# interleaved against its parent and the parent against itself (A/A), and the tip crowded (`--max-sessions 1`: half
# the bound is zero places, so every dial is asked to retry). docs/WIRE.md §How many sessions a server admits
#   lab/admission/cell.sh PARENT_BIN TIP_BIN COLD_OPEN_BIN PAIRS ROUNDS > rows.tsv
set -euo pipefail
parent=$1 tip=$2 cold_open=$3 pairs=${4:-12} rounds=${5:-30}
series=fixtures/us_cine_smoke/us_cine_smoke.sbnd
dir=$(mktemp -d)
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$dir/key.pem" -out "$dir/cert.pem" \
  -days 2 -nodes -subj /CN=localhost -addext subjectAltName=DNS:localhost,IP:127.0.0.1 2>/dev/null
one() {
  local label=$1 bin=$2 port=$((4500 + RANDOM % 400))
  shift 2
  NO_COLOR=1 RUST_LOG=series_server=warn "$bin" "$@" --port "$port" --bind 127.0.0.1 --series "$series" \
    --cert-pem "$dir/cert.pem" --key-pem "$dir/key.pem" >"$dir/server.log" 2>&1 &
  local pid=$!
  for _ in $(seq 100); do grep -q '^wt_url=' "$dir/server.log" && break; sleep 0.05; done
  printf '%s\t%s\t%s\n' "$pair" "$label" "$("$cold_open" --url "https://127.0.0.1:$port/" --rounds "$rounds")"
  kill "$pid"; wait "$pid" 2>/dev/null || true
}
printf 'pair\tvariant\tcold_open\n'
for pair in $(seq "$pairs"); do
  if ((pair % 2)); then one parent "$parent"; one tip "$tip"; one tip-crowded "$tip" --max-sessions 1; one parent-again "$parent"
  else one parent-again "$parent"; one tip-crowded "$tip" --max-sessions 1; one tip "$tip"; one parent "$parent"; fi
done
rm -rf "$dir"
