#!/usr/bin/env bash
# The phone's handover cell on an Android emulator: its networks, the default following Wi-Fi, then handover.py's rounds
# against the server on this host. The emulator is booted and the only adb device.
# docs/transport/evidence/emulator-network-switch.md
#
#   lab/session-survival/emulator_switch.sh <out-dir> [rounds]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
ROUNDS="${2:-10}"
HERE=lab/session-survival
T="$(mktemp -d)"
PIDS=()
trap 'for p in "${PIDS[@]:-}"; do kill "$p" 2>/dev/null || true; done; rm -rf "$T"' EXIT
log() { echo "$(date -u +%H:%M:%S) $*" | tee -a "$OUT/driver.log"; }
mask() { sed -E 's/([0-9]+\.[0-9]+\.[0-9]+)\.[0-9]+/\1.x/g'; }

cargo build -q --release -p series-server --features telemetry
cargo build -q -p pack-series
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$T/key.pem" -out "$T/cert.pem" \
  -days 2 -nodes -subj '/CN=localhost' 2>/dev/null
HASH=$(openssl x509 -in "$T/cert.pem" -outform DER | openssl dgst -sha256 | awk '{print $2}')
mkdir -p "$T/frames"
for i in $(seq 0 59); do head -c 102400 /dev/urandom > "$T/frames/$(printf '%03d' "$i").htj2k"; done
echo '{"frameCount": 60}' > "$T/m.json"
target/debug/pack-series --metadata "$T/m.json" --frames "$T/frames" --output "$T/series.sbnd" >/dev/null

# 10.0.2.2 is the emulator's alias for this host's loopback.
WTPACS_PATH_TELEMETRY=1 WTPACS_PATH_TELEMETRY_MS=200 WTPACS_PATH_TELEMETRY_PATH="$OUT/path.jsonl" \
  target/release/series-server --port 4433 --bind 127.0.0.1 --allow-origin http://localhost:8792 --series "$T/series.sbnd" \
  --cert-pem "$T/cert.pem" --key-pem "$T/key.pem" > "$OUT/server.log" 2>&1 &
PIDS+=("$!")
echo "{\"wt_url\": \"https://10.0.2.2:4433/\", \"cert_sha256\": \"$HASH\"}" > "$T/transport.json"
python3 server/dev-server.py --port 8792 --transport "$T/transport.json" > /dev/null 2>&1 &
PIDS+=("$!")
adb reverse tcp:8792 tcp:8792

log "networks"
python3 $HERE/emulator_networks.py networks | tee "$OUT/networks.json"
adb shell dumpsys connectivity | mask > "$OUT/connectivity-before.txt"
log "default following svc wifi"
python3 $HERE/emulator_networks.py switch --cycles 3 | tee "$OUT/default-switch.jsonl"

log "browser"
adb shell pm list packages | grep -E 'chrome|webview' | sort | tee "$OUT/browser.txt"
adb shell dumpsys package com.android.chrome | grep -E 'versionName|versionCode' | sort -u | tee -a "$OUT/browser.txt"
adb shell "echo '_ --disable-fre --no-default-browser-check --no-first-run' > /data/local/tmp/chrome-command-line"
adb shell am set-debug-app --persistent com.android.chrome
adb shell am start -W -n com.android.chrome/com.google.android.apps.chrome.Main -d about:blank > /dev/null
adb forward tcp:9222 localabstract:chrome_devtools_remote
for _ in $(seq 60); do curl -sf http://127.0.0.1:9222/json/version > "$OUT/devtools-version.json" && break; sleep 1; done
cat "$OUT/devtools-version.json"
echo "flags: $(adb shell cat /data/local/tmp/chrome-command-line)" | tee -a "$OUT/browser.txt"

log "diagnosis load, not counted: the page's console for 20 s"
python3 lab/phone/devtools.py --adb "$(command -v adb)" console --seconds 20 \
  --url "http://localhost:8792/$HERE/index.html?variant=built&fill=60&pace=500" > "$OUT/console.jsonl" || true
head -c 4000 "$OUT/console.jsonl"
echo "clocks: emulator $(adb shell date +%s%3N) host $(date +%s%3N)" | tee "$OUT/clocks.txt"
log "handover run"
python3 $HERE/handover.py --adb "$(command -v adb)" run --base http://localhost:8792 --out "$OUT/handover.jsonl" \
  --rounds "$ROUNDS" --fill 60 --pace 500 2>&1 | tee -a "$OUT/driver.log" || log "handover failed"
adb shell dumpsys connectivity | mask > "$OUT/connectivity-after.txt"
python3 $HERE/handover.py summary "$OUT/handover.jsonl" "$OUT/path.jsonl" | tee "$OUT/summary.txt"
