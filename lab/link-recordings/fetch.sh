#!/usr/bin/env bash
# Fetches the recordings of docs/transport/evidence/links-from-recordings.md into lab/.traces/links/ (never committed),
# refusing any bytes but the pinned ones, and writes each chosen recording as a mahimahi trace.
set -euo pipefail
cd "$(dirname "$0")/../.."
OUT=lab/.traces/links
mkdir -p "$OUT/raw"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

fetch() {  # url sha256 file
  [[ -f "$OUT/raw/$3" ]] || curl -sSfL -o "$OUT/raw/$3" "$1"
  echo "$2  $OUT/raw/$3" | sha256sum -c --quiet
}

fetch https://raw.githubusercontent.com/ravinet/mahimahi/f1346c38/traces/TMobile-LTE-driving.down \
  d48ff134fc29c36cc3c3dee203464246bd698f0faede42534a27b0cbe3057055 mahimahi-TMobile-LTE-driving.down
fetch https://raw.githubusercontent.com/williamsentosa95/cellreplay/2ca662cb01a222dd7fcc10f9ed79293803b4ef21/traces/cellular-traces.zip \
  1c69bfec9bea73814c56304ddd166c9975bbbd642e5d64428a06f6e57f395be3 cellreplay-cellular-traces.zip
fetch https://raw.githubusercontent.com/uccmisl/5Gdataset/306d92eba81cb4f1195d8b8eba625666a02a10ec/5G-production-dataset.zip \
  abc729d696b5e0ba34a9c6ed35a851f2868d2b5071be5efb8a49691c23bb1a9b raca-5G-production-dataset.zip

cp "$OUT/raw/mahimahi-TMobile-LTE-driving.down" "$OUT/lte-driving-2013.trace"
unzip -q -o -d "$TMP" "$OUT/raw/cellreplay-cellular-traces.zip" \
  tmobile/stationary-good/down-heavy-pdo tmobile/driving/down-heavy-pdo
cp "$TMP/tmobile/stationary-good/down-heavy-pdo" "$OUT/5g-mid-stationary-2024.trace"
cp "$TMP/tmobile/driving/down-heavy-pdo" "$OUT/5g-mid-driving-2024.trace"
LOG=5G-production-dataset/Download/Driving/B_2020.01.16_07.26.43.csv
unzip -q -o -d "$TMP" "$OUT/raw/raca-5G-production-dataset.zip" "$LOG"
cp "$TMP/$LOG" "$OUT/5g-lte-driving-2020.csv"
# shellcheck disable=SC2046
python3 lab/scripts/gen_step_trace.py $(python3 -I lab/link-recordings/rate_log_steps.py "$TMP/$LOG") \
  > "$OUT/5g-lte-driving-2020.trace"
sha256sum "$OUT"/*.trace
