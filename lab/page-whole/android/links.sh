#!/usr/bin/env bash
# The app's links on the booted emulator, docs/app/evidence/app-links-in-the-whole-app.md §Protocol; rows to OUT/rows.jsonl.
#   lab/page-whole/android/links.sh SERIES.sbnd METADATA.json WEBVIEW    adb and tshark on PATH, sudo; GRADLE= the gradle
#   command; series-server built --release, both app/jniLibs/<abi>/*.so, client/transport/ts/dist built. VISITS= a list of
#   ARM:VISIT[:LABEL[:DROP]] run in that order; LABEL, the arm the row is written under, differs from ARM in a mutant;
#   ROWS, the rows file in OUT (rows.jsonl). VISIT slow-MS is the visit slow, each decode MS late.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2 WEBVIEW=$3
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
PKG=net.wtpacs.pagewhole
SERVER_PORT=4433
BIN="${CARGO_TARGET_DIR:-$ROOT/target}/release"
# The capture's own folder: tshark, as root, cannot write into the runner's work tree.
CAP=$(mktemp -d) && chmod 777 "$CAP"

if [[ ! -f $HERE/app/build/outputs/apk/debug/app-debug.apk ]]; then
  openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$OUT/key.pem" -out "$OUT/cert.pem" -days 2 -nodes \
    -subj '/CN=localhost' -addext 'basicConstraints=critical,CA:FALSE' -addext 'keyUsage=critical,digitalSignature' \
    -addext 'extendedKeyUsage=serverAuth' -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1,IP:10.0.2.2' 2>/dev/null
fi
# The page's origin is the app's, not the server's host: the WebTransport arm is refused without it.
"$BIN/series-server" --port "$SERVER_PORT" --series "$SBND" --raw-quic --allow-origin http://127.0.0.1:47200 --cert-pem "$OUT/cert.pem" --key-pem "$OUT/key.pem" \
  > "$OUT/server.out" 2> "$OUT/server.log" &
SERVER=$!
trap 'kill $SERVER 2>/dev/null || true; wait $SERVER 2>/dev/null || true' EXIT
until grep -q '^cert_sha256=' "$OUT/server.out"; do kill -0 $SERVER; sleep 0.2; done
hash=$(sed -n 's/^cert_sha256=//p' "$OUT/server.out")

if [[ ! -f $HERE/app/build/outputs/apk/debug/app-debug.apk ]]; then
  SITE="$OUT/site"
  rm -rf "$SITE" && mkdir -p "$SITE/series" "$SITE/wt" "$OUT/lab"
  { git -C "$ROOT" ls-files client lab/viewer lab/frame-clock | grep -E '\.(js|html|css|wasm|sha256)$' | grep -vE '^client/(contract|native)/|\.test\.'
    echo client/transport/ts/dist/ws-session.js; echo client/transport/ts/dist/app-session.js; echo lab/page-whole/android/slow-decoder.js; } | tar -C "$ROOT" -cf - -T - | tar -C "$SITE" -xf -
  cp "$METADATA" "$SITE/series/metadata"
  printf '{"wt_url": "https://10.0.2.2:%s/", "cert_sha256": "%s"}\n' "$SERVER_PORT" "$hash" > "$SITE/wt/dev-transport.json"
  cp "$ROOT/lab/viewer-shell/drive.js" "$OUT/lab/"
  (cd "$HERE" && SITE="$SITE" LAB="$OUT/lab" $GRADLE assembleDebug)
fi
adb install -r "$HERE/app/build/outputs/apk/debug/app-debug.apk" > /dev/null
webview=$(adb shell dumpsys webviewupdate | tr -d '\r' | sed -n 's/.*Current WebView package (name, version): //p')

file() { adb exec-out cat "/sdcard/Android/data/$PKG/files/$1" 2>/dev/null || true; }

wait_for() {
  local got
  for _ in $(seq "$2"); do
    got=$(file "$1.json")
    [[ $got == '{'* ]] && { echo "$got"; return; }
    sleep 1
  done
  got=$(file events.json)
  echo "{\"timeout\": ${got:-null}}"
}

# The server's side of the visit's capture: the ALPN each client offered, and the bytes the server sent each second.
wire() {
  local alpn bytes
  alpn=$(tshark -r "$1" -Y 'tls.handshake.type == 1' -T fields -e tls.handshake.extensions_alpn_str 2>/dev/null | sort | uniq -c |
    python3 -I -c 'import json, sys; print(json.dumps({l.split()[1]: int(l.split()[0]) for l in sys.stdin if len(l.split()) > 1}))' || true)
  bytes=$(tshark -r "$1" -Y "udp.srcport == $SERVER_PORT" -T fields -e frame.time_epoch -e udp.length 2>/dev/null | python3 -I -c 'import collections, json, sys
s = collections.Counter()
for l in sys.stdin:
    t, n = l.split()
    s[int(float(t))] += int(n)
print(json.dumps(sorted(s.items())))' || true)
  printf '{"alpn": %s, "server_udp_bytes_by_s": %s}' "${alpn:-null}" "${bytes:-null}"
}

visit() {
  local arm=$1 name=$2 shown=$2 label=${3:-$1} drop=${4:-} link pid result crash secs=420 extra=()
  link=$([[ $arm == journal ]] && echo app || echo "$arm")
  [[ -n $drop ]] && extra=(--es drop "$drop")
  [[ $name == hold ]] && extra+=(--ei ringBytes $((2 << 20)) --ei holdS 20)
  [[ $name == rubbish || $name == probe-session ]] && secs=150
  [[ $name == slow-* ]] && extra+=(--ei decodeMs "${name#slow-}") && name=slow
  adb shell pm clear "$PKG" > /dev/null
  adb logcat -b crash -c
  sudo rm -f "$CAP/visit.pcap"
  sudo sh -c 'tshark -q -i any -f "udp port $1" -w "$2/visit.pcap" > "$2/tshark.log" 2>&1 & echo $! > "$2/tshark.pid"' - "$SERVER_PORT" "$CAP"
  sleep 3
  adb shell "am start -W -S -n $PKG/.MainActivity --es visit $name --es link $link ${extra[*]}" > /dev/null
  pid=$(adb shell pidof "$PKG" | tr -d '\r' || true)
  result=$(wait_for "$name" "$secs")
  sleep 1
  sudo kill -INT "$(cat "$CAP/tshark.pid")" || true
  timeout 30 bash -c "while sudo kill -0 $(cat "$CAP/tshark.pid") 2> /dev/null; do sleep 0.5; done" || true
  sudo chmod a+r "$CAP/visit.pcap" || true; cat "$CAP/tshark.log" >> "$OUT/tshark.log"
  adb logcat -b crash -d > "$CAP/crash.txt" || true
  crash=$(grep -c "$PKG" "$CAP/crash.txt" || true)
  [[ $crash == 0 ]] || { echo "== $WEBVIEW $label $name"; cat "$CAP/crash.txt"; } >> "$OUT/crash.txt"
  # A process gone or changed: every buffer's lines for it, the uncaught exception's stack among them.
  [[ -n $pid && $pid == "$(adb shell pidof "$PKG" | tr -d '\r')" && $crash == 0 ]] ||
    { adb logcat -d -b all -v threadtime | awk -v p="$pid" '$3 == p' > "$OUT/death-$(date +%s)-pid-${pid:-none}.txt" || true; }
  printf '{"webview": "%s", "label": "%s", "arm": "%s", "visit": "%s", "drop": "%s", "pid_start": "%s", "pid_end": "%s", "crash_lines": %s, "wire": %s, "relay_log": %s, "result": %s}\n' \
    "$WEBVIEW $webview" "$label" "$arm" "$shown" "$drop" "$pid" "$(adb shell pidof "$PKG" | tr -d '\r')" "$crash" "$(wire "$CAP/visit.pcap")" \
    "$(file relay.log | grep -E ' session [0-9]+ (opened|ended)' | tail -40 | python3 -I -c 'import json, sys; print(json.dumps(sys.stdin.read().splitlines()))')" "$result" >> "$OUT/${ROWS:-rows.jsonl}"
  echo "$WEBVIEW $label($arm) $shown $drop: $(tail -1 "$OUT/${ROWS:-rows.jsonl}" | head -c 200)"
  adb shell am force-stop "$PKG"
}

for v in ${VISITS:?}; do
  IFS=: read -r arm name label drop <<< "$v"
  visit "$arm" "$name" "$label" "$drop"
done
