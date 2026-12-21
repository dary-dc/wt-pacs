#!/usr/bin/env bash
# switches.py's dry run on one host: desktop Chromium over DevTools, each switch simulated in the page (README.md
# §Switches on the phone). It checks the driver and the rows, and times nothing.
#
#   lab/session-survival/switches_dry.sh [out-dir] [switches.py args...]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
OUT="${1:-$(mktemp -d)}"
shift || true
mkdir -p "$OUT"
T="$(mktemp -d)"
PIDS=()
cleanup() {
  for p in "${PIDS[@]:-}"; do kill "$p" 2>/dev/null || true; done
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
for i in $(seq 0 39); do head -c 102400 /dev/urandom > "$T/frames/$(printf '%03d' "$i").htj2k"; done
echo '{"frameCount": 40}' > "$T/m.json"
target/debug/pack-series --metadata "$T/m.json" --frames "$T/frames" --output "$T/series.sbnd" >/dev/null

SRV=$((30000 + RANDOM % 5000)) HTTP=$((35000 + RANDOM % 5000)) DT=$((40000 + RANDOM % 5000))
target/release/series-server --port "$SRV" --bind 127.0.0.1 --series "$T/series.sbnd" \
  --cert-pem "$T/cert.pem" --key-pem "$T/key.pem" > "$OUT/server.log" 2>&1 &
PIDS+=("$!")
echo "{\"wt_url\": \"https://127.0.0.1:$SRV/\", \"cert_sha256\": \"$HASH\"}" > "$T/transport.json"
python3 server/dev-server.py --port "$HTTP" --transport "$T/transport.json" > /dev/null 2>&1 &
PIDS+=("$!")
CHROME="${CHROME_PATH:-$(NODE_PATH="${NODE_PATH:-$(npm root -g)}" node -e "console.log(require('playwright').chromium.executablePath())")}"
"$CHROME" --headless=new --no-sandbox --remote-debugging-port="$DT" --user-data-dir="$T/profile" \
  --disable-background-timer-throttling --disable-renderer-backgrounding about:blank > "$OUT/chrome.log" 2>&1 &
PIDS+=("$!")
for _ in $(seq 1 50); do curl -fs "http://127.0.0.1:$DT/json/version" >/dev/null && curl -fs "http://127.0.0.1:$HTTP/wt/dev-transport.json" >/dev/null && break; sleep 0.2; done

[[ $# -gt 0 ]] || set -- --arm off= --arm redial=change=redial --arm "failure=change=redial&follow=failure" \
  --rounds 2 --fill 40 --pace 200 --switch wifi-off@3 --switch wifi-on@6
python3 lab/session-survival/switches.py --simulate --port "$DT" --base "http://127.0.0.1:$HTTP" \
  --transport "$T/transport.json" --out "$OUT/rows.jsonl" --settle 1 "$@"
echo "rows in $OUT"
