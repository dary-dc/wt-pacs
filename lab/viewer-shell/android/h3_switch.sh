#!/usr/bin/env bash
# The HTTP/3 fetch link apart: frames-over-http3.md's fetch-fill rounds with the page in this shell's WebView, Wi-Fi
# dropped and returned in each. docs/native/evidence/viewer-without-socket.md §The visits and the passes
#
#   lab/viewer-shell/android/h3_switch.sh <tree> <shell.apk> <out-dir> [rounds]
# <tree>: a checkout of claude/frames-over-http3-design (its server's lab GET path and session-survival tools); the
# emulator booted, the only adb device, with the WebView to drive already its provider.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
TREE="$(cd "$1" && pwd)" APK=$2
OUT="$(mkdir -p "$3" && cd "$3" && pwd)"
ROUNDS="${4:-10}"
PACE_MS=500
cd "$TREE"
S=lab/session-survival
T="$(mktemp -d)"
PIDS=()
trap 'for p in "${PIDS[@]:-}"; do kill "$p" 2>/dev/null || true; done; rm -rf "$T"' EXIT
log() { echo "$(date -u +%H:%M:%S) $*" | tee -a "$OUT/driver.log"; }

adb root && adb wait-for-device
cargo build -q --release -p series-server --features telemetry,lab-get
cargo build -q -p pack-series
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$T/key.pem" -out "$T/cert.pem" \
  -days 2 -nodes -subj '/CN=localhost' 2>/dev/null
HASH=$(openssl x509 -in "$T/cert.pem" -outform DER | openssl dgst -sha256 | awk '{print $2}')
SPKI=$(openssl x509 -in "$T/cert.pem" -pubkey -noout | openssl pkey -pubin -outform DER | openssl dgst -sha256 -binary | base64)
mkdir -p "$T/frames"
for i in $(seq 0 59); do head -c 102400 /dev/urandom > "$T/frames/$(printf '%03d' "$i").htj2k"; done
echo '{"frameCount": 60}' > "$T/m.json"
target/debug/pack-series --metadata "$T/m.json" --frames "$T/frames" --output "$T/cell.sbnd" >/dev/null
python3 -c "import sys; from pathlib import Path; sys.path.insert(0, 'lab/host'); import h3; h3.content(['cell'], Path(sys.argv[1]), Path(sys.argv[2]))" "$T" "$T/www"

# 10.0.2.2 is the emulator's alias for this host's loopback.
target/release/series-server --port 4433 --bind 127.0.0.1 --allow-origin http://localhost:8792 --series "$T/cell.sbnd" \
  --cert-pem "$T/cert.pem" --key-pem "$T/key.pem" --lab-get-port 4443 --lab-get-root "$T/www" \
  --lab-get-pace-ms "$PACE_MS" --lab-get-rows "$OUT/lab-get.jsonl" > "$OUT/server.log" 2>&1 &
PIDS+=("$!")
echo "{\"wt_url\": \"https://10.0.2.2:4433/\", \"cert_sha256\": \"$HASH\"}" > "$T/transport.json"
python3 server/dev-server.py --port 8792 --transport "$T/transport.json" > /dev/null 2>&1 &
PIDS+=("$!")
adb reverse tcp:8792 tcp:8792

# A WebView reads its flags from this file on a debuggable device: the two the Chromium arm was given, the whole
# certificate check off in case the list alone is not honoured, and its net log, which says why a GET failed.
echo "debuggable: $(adb shell getprop ro.debuggable | tr -d '\r')" | tee "$OUT/webview.txt"
adb shell "echo '_ --origin-to-force-quic-on=10.0.2.2:4443 --ignore-certificate-errors-spki-list=$SPKI --ignore-certificate-errors --log-net-log=netlog.json' > /data/local/tmp/webview-command-line"
adb shell dumpsys webviewupdate | grep -i "current webview package" | tee -a "$OUT/webview.txt"
adb install -r "$APK" > /dev/null

log "cellular's holders disabled, as the Chromium arm"
adb shell settings put global mobile_data_always_on 0
for pkg in $(python3 $S/emulator_networks.py holders); do
  echo "$pkg: $(adb shell pm disable-user --user 0 "$pkg" 2>&1 | tr -d '\r')" | tee -a "$OUT/cellular-holders.txt"
done
python3 $S/emulator_networks.py switch --cycles 2 > "$OUT/default-switch.jsonl"
echo "clocks: emulator $(adb shell date +%s%3N) host $(date +%s%3N)" | tee "$OUT/clocks.txt"
python3 $S/emulator_networks.py watch > "$OUT/watch.jsonl" &
PIDS+=("$!")
python3 $S/emulator_networks.py sockets > "$OUT/sockets.jsonl" &
PIDS+=("$!")
for _ in $(seq 60); do python3 $S/emulator_networks.py networks | grep -q CELLULAR || break; sleep 2; done

log "rounds"
python3 "$HERE/webview_handover.py" --adb "$(command -v adb)" run --base http://localhost:8792 --out "$OUT/handover.jsonl" \
  --rounds "$ROUNDS" --arms fetch-fill --fill 60 --pace 0 --series cell --fetch-origin https://10.0.2.2:4443 \
  --fill-ms $((60 * 2 * PACE_MS)) 2>&1 | tee -a "$OUT/driver.log" || log "rounds failed"
adb shell am force-stop net.wtpacs.viewershell
adb exec-out run-as net.wtpacs.viewershell sh -c 'cat app_webview/netlog.json 2>/dev/null || find . -name "netlog*" -exec cat {} +' \
  | gzip > "$OUT/netlog.json.gz" || true
[[ -s "$OUT/handover.jsonl" ]] || { log "no round reached: a setup run"; exit 1; }
python3 $S/emulator_networks.py rounds "$OUT/handover.jsonl" "$OUT/watch.jsonl" "$OUT/clocks.txt" | tee "$OUT/rounds.jsonl"
python3 $S/handover.py lab-get-summary "$OUT/handover.jsonl" "$OUT/lab-get.jsonl" | tee "$OUT/summary-fetch.txt"
