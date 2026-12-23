#!/usr/bin/env bash
# The phone's handover cell on an Android emulator: its networks, the default following Wi-Fi, then handover.py's rounds
# against the server on this host. The emulator is booted and the only adb device.
# docs/transport/evidence/emulator-network-switch.md
#
#   BROWSER=<package> [MOBILE_DATA_ALWAYS_ON=0|1] [CELLULAR_HOLDERS_OFF=1] [ARMS=a,b] [SEED=n] [SOCKETS=1] [H3=1] \
#     [LAB_GET=<ms between 64 KiB parts>] \
#     lab/session-survival/emulator_switch.sh <out-dir> [rounds] [pace-ms]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
ROUNDS="${2:-10}"
PACE="${3:-1000}"
BROWSER="${BROWSER:-com.android.chrome}"
HERE=lab/session-survival
T="$(mktemp -d)"
PIDS=()
trap 'for p in "${PIDS[@]:-}"; do kill "$p" 2>/dev/null || true; done; rm -rf "$T"' EXIT
log() { echo "$(date -u +%H:%M:%S) $*" | tee -a "$OUT/driver.log"; }
mask() { sed -E 's/([0-9]+\.[0-9]+\.[0-9]+)\.[0-9]+/\1.x/g'; }

if [[ -n "${SOCKETS:-}" ]]; then  # /proc/net/udp names the sockets' local addresses to root only
  adb root && adb wait-for-device && adb shell id
fi
cargo build -q --release -p series-server --features "telemetry${LAB_GET:+,lab-get}"
cargo build -q -p pack-series
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$T/key.pem" -out "$T/cert.pem" \
  -days 2 -nodes -subj '/CN=localhost' 2>/dev/null
HASH=$(openssl x509 -in "$T/cert.pem" -outform DER | openssl dgst -sha256 | awk '{print $2}')
mkdir -p "$T/frames"
for i in $(seq 0 59); do head -c 102400 /dev/urandom > "$T/frames/$(printf '%03d' "$i").htj2k"; done
echo '{"frameCount": 60}' > "$T/m.json"
target/debug/pack-series --metadata "$T/m.json" --frames "$T/frames" --output "$T/series.sbnd" >/dev/null

# 10.0.2.2 is the emulator's alias for this host's loopback.
LAB_GET_FLAGS=()
FETCH_ARGS=()
FLAGS='_ --disable-fre --no-default-browser-check --no-first-run'
if [[ -n "${LAB_GET:-}" ]]; then  # the fetch arm against this server's lab GET path: docs/transport/evidence/frames-over-http3.md
  cp "$T/series.sbnd" "$T/cell.sbnd"
  python3 -c "import sys; from pathlib import Path; sys.path.insert(0, 'lab/host'); import h3; h3.content(['cell'], Path(sys.argv[1]), Path(sys.argv[2]))" "$T" "$T/www"
  LAB_GET_FLAGS=(--lab-get-port 4443 --lab-get-root "$T/www" --lab-get-pace-ms "$LAB_GET" --lab-get-rows "$OUT/lab-get.jsonl")
  FETCH_ARGS=(--series cell --fetch-origin https://10.0.2.2:4443 --fill-ms $((60 * 2 * LAB_GET)))
  SPKI=$(openssl x509 -in "$T/cert.pem" -pubkey -noout | openssl pkey -pubin -outform DER | openssl dgst -sha256 -binary | base64)
  FLAGS="$FLAGS --origin-to-force-quic-on=10.0.2.2:4443 --ignore-certificate-errors-spki-list=$SPKI"
fi
WTPACS_PATH_TELEMETRY=1 WTPACS_PATH_TELEMETRY_MS=200 WTPACS_PATH_TELEMETRY_PATH="$OUT/path.jsonl" \
  target/release/series-server --port 4433 --bind 127.0.0.1 --allow-origin http://localhost:8792 --series "$T/series.sbnd" \
  --cert-pem "$T/cert.pem" --key-pem "$T/key.pem" "${LAB_GET_FLAGS[@]}" > "$OUT/server.log" 2>&1 &
PIDS+=("$!")
H3_URL=
if [[ -n "${H3:-}" ]]; then  # one slow HTTP/3 body fetched beside each fill: docs/transport/evidence/http3-switch.md
  cargo build -q --release -p http3-get
  target/release/http3-get --port 4443 --bind 127.0.0.1 --cert-pem "$T/cert.pem" --key-pem "$T/key.pem" \
    > "$OUT/h3-path.jsonl" 2> "$OUT/h3-server.log" &
  PIDS+=("$!")
  SPKI=$(openssl x509 -in "$T/cert.pem" -pubkey -noout | openssl pkey -pubin -outform DER | openssl dgst -sha256 -binary | base64)
  FLAGS="$FLAGS --origin-to-force-quic-on=10.0.2.2:4443 --ignore-certificate-errors-spki-list=$SPKI"
  H3_URL=', "h3_url": "https://10.0.2.2:4443/body"'
fi
echo "{\"wt_url\": \"https://10.0.2.2:4433/\", \"cert_sha256\": \"$HASH\"$H3_URL}" > "$T/transport.json"
python3 server/dev-server.py --port 8792 --transport "$T/transport.json" > /dev/null 2>&1 &
PIDS+=("$!")
adb reverse tcp:8792 tcp:8792

log "networks"
python3 $HERE/emulator_networks.py networks | tee "$OUT/networks.json"
adb shell dumpsys connectivity | mask > "$OUT/connectivity-before.txt"
always_on() { echo "$1: mobile_data_always_on $(adb shell settings get global mobile_data_always_on | tr -d '\r')" \
  "persist.netmon.linger '$(adb shell getprop persist.netmon.linger | tr -d '\r')'" | tee -a "$OUT/always-on.txt"; }
if [[ -n "${MOBILE_DATA_ALWAYS_ON:-}" ]]; then
  always_on "found"
  adb shell settings put global mobile_data_always_on "$MOBILE_DATA_ALWAYS_ON"
  always_on "set"
fi
if [[ -n "${CELLULAR_HOLDERS_OFF:-}" ]]; then  # cellular down while Wi-Fi is default, as on the phone: http3-switch.md
  log "cellular's holders disabled"
  for pkg in $(python3 $HERE/emulator_networks.py holders); do
    echo "$pkg: $(adb shell pm disable-user --user 0 "$pkg" 2>&1 | tr -d '\r')" | tee -a "$OUT/cellular-holders.txt"
  done
  touch "$OUT/cellular-holders.txt"
fi
log "default following svc wifi"
python3 $HERE/emulator_networks.py switch --cycles 3 | tee "$OUT/default-switch.jsonl"

log "browser"
adb shell pm list packages | grep -E 'chrome|chromium|webview' | sort | tee "$OUT/browser.txt"
echo "driven: $BROWSER" | tee -a "$OUT/browser.txt"
adb shell dumpsys package "$BROWSER" | grep -E 'versionName|versionCode' | sort -u | tee -a "$OUT/browser.txt"
adb shell "echo '$FLAGS' > /data/local/tmp/chrome-command-line"
adb shell am force-stop com.android.chrome
adb shell am set-debug-app --persistent "$BROWSER"
adb shell pm grant "$BROWSER" android.permission.POST_NOTIFICATIONS  # else its prompt blocks DevTools' new tab
adb shell am start -W -n "$BROWSER/com.google.android.apps.chrome.Main" -d about:blank | tee -a "$OUT/browser.txt"
adb forward tcp:9222 localabstract:chrome_devtools_remote
for _ in $(seq 60); do curl -sf http://127.0.0.1:9222/json/version > "$OUT/devtools-version.json" && break; sleep 1; done
cat "$OUT/devtools-version.json"
if ! curl -sf -X PUT "http://127.0.0.1:9222/json/new?about:blank" > /dev/null; then
  log "DevTools refuses a new tab ($(curl -s -X PUT 'http://127.0.0.1:9222/json/new?about:blank')): tabs open by intent"
fi
echo "flags: $(adb shell cat /data/local/tmp/chrome-command-line)" | tee -a "$OUT/browser.txt"

log "diagnosis load, not counted: the page's console for 20 s"
python3 lab/phone/devtools.py --adb "$(command -v adb)" console --seconds 20 \
  --url "http://localhost:8792/$HERE/index.html?variant=built&fill=60&pace=$PACE" > "$OUT/console.jsonl" || true
head -c 4000 "$OUT/console.jsonl"
echo "clocks: emulator $(adb shell date +%s%3N) host $(date +%s%3N)" | tee "$OUT/clocks.txt"
python3 $HERE/emulator_networks.py watch > "$OUT/watch.jsonl" &
PIDS+=("$!")
if [[ -n "${SOCKETS:-}" ]]; then
  python3 $HERE/emulator_networks.py sockets > "$OUT/sockets.jsonl" &
  PIDS+=("$!")
fi
if [[ -n "${CELLULAR_HOLDERS_OFF:-}" ]]; then
  for _ in $(seq 60); do python3 $HERE/emulator_networks.py networks | grep -q CELLULAR || break; sleep 2; done
  log "before round 0: $(python3 $HERE/emulator_networks.py networks | grep -q CELLULAR && echo 'cellular up' || echo 'cellular down')"
fi
log "handover run"
python3 $HERE/handover.py --adb "$(command -v adb)" run --base http://localhost:8792 --out "$OUT/handover.jsonl" \
  --rounds "$ROUNDS" --arms "${ARMS:-built}" ${SEED:+--seed "$SEED"} --fill 60 --pace "$PACE" "${FETCH_ARGS[@]}" 2>&1 | tee -a "$OUT/driver.log" || log "handover failed"
sleep 5
adb shell dumpsys connectivity | mask > "$OUT/connectivity-after.txt"
[[ -z "${MOBILE_DATA_ALWAYS_ON:-}" ]] || always_on "after the rounds"
[[ -s "$OUT/handover.jsonl" ]] || { log "no round reached: a setup run"; exit 1; }
python3 $HERE/emulator_networks.py rounds "$OUT/handover.jsonl" "$OUT/watch.jsonl" ${CELLULAR_HOLDERS_OFF:+"$OUT/clocks.txt"} | tee "$OUT/rounds.jsonl"
python3 $HERE/handover.py summary "$OUT/handover.jsonl" "$OUT/path.jsonl" ${H3:+"$OUT/h3-path.jsonl"} | tee "$OUT/summary.txt"
if [[ -n "${LAB_GET:-}" ]]; then
  python3 $HERE/handover.py lab-get-summary "$OUT/handover.jsonl" "$OUT/lab-get.jsonl" | tee "$OUT/summary-fetch.txt"
fi
if [[ -n "${SOCKETS:-}" ]]; then
  python3 $HERE/emulator_networks.py order "$OUT/handover.jsonl" "$OUT/sockets.jsonl" "$OUT/clocks.txt" | tee "$OUT/order.jsonl"
fi
