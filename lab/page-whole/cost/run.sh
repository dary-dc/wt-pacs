#!/usr/bin/env bash
# The four arms of docs/app/evidence/page-whole-phone-cost.md on one device, ROUNDS rounds in a seeded order, each visit's
# samples, result and proof in OUT/<round>-<arm>/, then OUT/rows.jsonl and OUT/verdict.json.
#   lab/page-whole/cost/run.sh SERIES.sbnd METADATA.json COMPOSE_APK
#   ADDR= the laptop's address the device reaches (a phone: the laptop's on its Wi-Fi; default the emulator's 10.0.2.2);
#   CHROME= a Chrome channel's package used for nothing else; ROUNDS (7); WIFI= the device's Wi-Fi interface (wlan0);
#   GRADLE= the gradle command; NDK=; adb, cargo, node on PATH. MUTANT=relay-on-host|other-network, ARM= the arm it hits;
#   ARMS= the arms run (all four); VISIT=traced adds the first picture's steps to (a)'s and (b)'s results (fill).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND="$(realpath "$1")" METADATA="$(realpath "$2")" COMPOSE_APK="$(realpath "$3")"
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS=${ROUNDS:-7} VISIT=${VISIT:-fill} ADDR=${ADDR:-10.0.2.2} WIFI=${WIFI:-wlan0} CHROME=${CHROME:-com.android.chrome} MUTANT=${MUTANT:-}
APP=net.wtpacs.pagewhole COMPOSE=net.wtpacs.composeapp
SERVER_PORT=4433 PAGE_PORT=8765 HOST_RELAY_PORT=47300 LINGER=15 DEADLINE=420
CHECK="/client/viewer/index.html?check=1&deadline=300"
BIN="${CARGO_TARGET_DIR:-$ROOT/target}/release"
# The emulator reaches the laptop's loopback at 10.0.2.2; a phone, the laptop's own Wi-Fi address.
BIND=$([[ $ADDR == 10.0.2.2 ]] && echo 127.0.0.1 || echo "$ADDR")
started=$(date +%s)

PIDS=()
trap 'kill "${PIDS[@]}" 2>/dev/null || true; adb reverse --remove-all || true; adb shell svc wifi enable || true
  adb shell am clear-debug-app || true' EXIT

{
  echo "emulator=$(adb shell getprop ro.kernel.qemu | tr -d '\r')"
  echo "model=$(adb shell getprop ro.product.model | tr -d '\r') sdk=$(adb shell getprop ro.build.version.sdk | tr -d '\r')"
  echo "page_size=$(adb shell getconf PAGESIZE | tr -d '\r') abi=$(adb shell getprop ro.product.cpu.abi | tr -d '\r')"
  echo "clk_tck=$(adb shell getconf CLK_TCK | tr -d '\r')"
  adb shell cat /proc/meminfo | head -1
  WEBVIEW=$(adb shell dumpsys webviewupdate | grep -m1 -i 'current webview package' | grep -oE '\([a-z][a-z0-9_]*(\.[a-z0-9_]+)+' | head -1 | tr -d '(')
  echo "webview=$WEBVIEW $(adb shell dumpsys package "$WEBVIEW" | grep -m1 versionName | tr -d ' \r')"
  echo "chrome=$CHROME $(adb shell dumpsys package "$CHROME" | grep -m1 versionName | tr -d ' \r')"
  echo "mutant=$MUTANT arm=${ARM:-}"
} | tee "$OUT/device-arms.txt"
WEBVIEW=$(sed -n 's/^webview=\([^ ]*\).*/\1/p' "$OUT/device-arms.txt")

# The one server every arm dials: raw QUIC and WebTransport on one port, one certificate.
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$OUT/key.pem" -out "$OUT/cert.pem" -days 2 -nodes \
  -subj '/CN=localhost' -addext 'basicConstraints=critical,CA:FALSE' -addext 'keyUsage=critical,digitalSignature' \
  -addext 'extendedKeyUsage=serverAuth' -addext "subjectAltName=DNS:localhost,IP:127.0.0.1,IP:$ADDR" 2>/dev/null
"$BIN/series-server" --port "$SERVER_PORT" --series "$SBND" --raw-quic --websocket --cert-pem "$OUT/cert.pem" --key-pem "$OUT/key.pem" \
  --allow-origin "http://$ADDR:$PAGE_PORT" --allow-origin "http://127.0.0.1:47200" > "$OUT/server.out" 2> "$OUT/server.log" &
PIDS+=($!)
until grep -q '^cert_sha256=' "$OUT/server.out"; do kill -0 "${PIDS[-1]}" || { cat "$OUT/server.log"; exit 1; }; sleep 0.2; done
hash=$(sed -n 's/^cert_sha256=//p' "$OUT/server.out")
printf '{"wt_url": "https://%s:%s/", "cert_sha256": "%s"}\n' "$ADDR" "$SERVER_PORT" "$hash" > "$OUT/transport.json"

# (a) and (b): one APK, the page's tree as lab/page-whole/android/run.sh makes it.
SITE="$OUT/site"
rm -rf "$SITE" && mkdir -p "$SITE/series" "$SITE/wt" "$OUT/lab"
{ git -C "$ROOT" ls-files client lab/viewer lab/frame-clock | grep -E '\.(js|html|css|wasm|sha256)$' | grep -vE '^client/(contract|native)/|\.test\.'
  echo client/transport/ts/dist/ws-session.js; } | tar -C "$ROOT" -cf - -T - | tar -C "$SITE" -xf -
cp "$METADATA" "$SITE/series/metadata"
cp "$OUT/transport.json" "$SITE/wt/dev-transport.json"
cp "$ROOT/lab/viewer-shell/drive.js" "$OUT/lab/"
"$HERE/libs.sh" arm64-v8a x86_64 | tee "$OUT/libs.txt"
F="$ROOT/lab/page-whole/android/app/src/main/kotlin/net/wtpacs/pagewhole/MainActivity.kt"
if [[ $MUTANT == relay-on-host ]]; then
  # The mutant: the page dials a relay on the laptop through adb reverse; the app's own relay still starts, unused.
  (cd "$ROOT/lab" && cargo build -q --release -p loopback-relay)
  "$BIN/loopback-relay" --listen "127.0.0.1:$HOST_RELAY_PORT" --server "https://127.0.0.1:$SERVER_PORT/" --cert-sha256 "$hash" \
    > "$OUT/host-relay.out" 2> "$OUT/host-relay.log" &
  PIDS+=($!)
  until grep -q 'ws_url' "$OUT/host-relay.out"; do kill -0 "${PIDS[-1]}" || { cat "$OUT/host-relay.log"; exit 1; }; sleep 0.2; done
  url=$(grep -o 'ws://[^" ]*' "$OUT/host-relay.out" | head -1)
  cp "$F" "$OUT/MainActivity.kt.orig"
  sed -i "s|.put(\"ws_url\", \"ws://127.0.0.1:\$port/?key=\$key\")|.put(\"ws_url\", \"$url\")|" "$F"
  grep -q "$url" "$F" || { echo "the mutant's edit did not apply"; exit 1; }
  adb reverse "tcp:$HOST_RELAY_PORT" "tcp:$HOST_RELAY_PORT"
fi
(cd "$ROOT/lab/page-whole/android" && SITE="$SITE" LAB="$OUT/lab" $GRADLE assembleDebug)
[[ $MUTANT == relay-on-host ]] && cp "$OUT/MainActivity.kt.orig" "$F"
APK="$ROOT/lab/page-whole/android/app/build/outputs/apk/debug/app-debug.apk"
adb install -r "$APK" > /dev/null
[[ -f $COMPOSE_APK ]] && adb install -r "$COMPOSE_APK" > /dev/null
echo "apk_bytes=$(stat -c %s "$APK") compose_apk_bytes=$(stat -c %s "$COMPOSE_APK" 2> /dev/null || echo none) series_bytes=$(stat -c %s "$SBND")" >> "$OUT/device-arms.txt"

# (c): the same page tree from the laptop, the product's host's policy also connecting to the server.
python3 -I "$ROOT/lab/app-client-cost/page_host.py" "$ROOT" "$ADDR" --port "$PAGE_PORT" --bind "$BIND" --metadata "$METADATA" \
  --transport "$OUT/transport.json" > "$OUT/page.out" 2> "$OUT/page.log" &
PIDS+=($!)
until grep -q '^port=' "$OUT/page.out"; do kill -0 "${PIDS[-1]}" || { cat "$OUT/page.log"; exit 1; }; sleep 0.2; done
adb shell "echo '_ --disable-fre --no-default-browser-check --no-first-run --unsafely-treat-insecure-origin-as-secure=http://$ADDR:$PAGE_PORT' > /data/local/tmp/chrome-command-line"
adb shell am set-debug-app --persistent "$CHROME"

# (d): Compose's visit file, naming the same server.
python3 -I -c 'import json, sys; print(json.dumps({"url": sys.argv[2], "cert": sys.argv[3], "metadata": json.load(open(sys.argv[1]))}))' \
  "$METADATA" "https://$ADDR:$SERVER_PORT/" "$hash" > "$OUT/compose-visit.json"
mkdir -p "$OUT/compose" && cp "$OUT/compose-visit.json" "$OUT/compose/visit.json"

app_file() {
  for _ in $(seq "$3"); do
    got=$(adb exec-out run-as "$1" cat "files/$2" 2>/dev/null || true)
    if [[ $got == '{'* ]]; then echo "$got"; return; fi
    sleep 1
  done
  echo null
}

launch() {
  case $1 in
    relay) adb shell "am start -W -n $APP/.MainActivity --es visit $VISIT" > /dev/null ;;
    own) adb shell "am start -W -n $APP/.MainActivity --es visit $VISIT --es transport page" > /dev/null ;;
    chrome) adb shell "am start -W -a android.intent.action.VIEW -d 'http://$ADDR:$PAGE_PORT$CHECK' -n $CHROME/com.google.android.apps.chrome.Main" > /dev/null ;;
    compose) adb shell "am start -W -n $COMPOSE/.MainActivity --es visit plain" > /dev/null ;;
  esac
}

# The page's own result in the shape costs.py's exact_page reads: {"page": __viewerResult}.
result() {
  case $1 in
    relay | own) app_file "$APP" "$VISIT.json" "$DEADLINE" | python3 -I -c 'import json, sys; r = json.load(sys.stdin)
print(json.dumps({"page": r["page"].get("result") if isinstance(r, dict) and isinstance(r.get("page"), dict) else r}))' ;;
    chrome) adb forward tcp:9222 localabstract:chrome_devtools_remote > /dev/null; python3 -I "$ROOT/lab/app-client-cost/browser.py" "$ROOT" "$DEADLINE" ;;
    compose) app_file "$COMPOSE" done-plain.json "$DEADLINE" > /dev/null; app_file "$COMPOSE" plain.json 1 ;;
  esac
}

keep_compose() {
  local dir="$OUT/compose/$1-plain"
  mkdir -p "$dir"
  for f in plain.json first.rgba first.samples jump.rgba jump.samples scroll.rgba scroll.samples; do
    adb exec-out run-as "$COMPOSE" cat "files/$f" > "$dir/$f" 2> /dev/null || rm -f "$dir/$f"
  done
}

# What is on the laptop and the device's interfaces, for the proof: page-whole-phone-cost.md §Every visit proves its arm.
around() {
  adb reverse --list > "$1/reverse-$2.txt" 2>&1 || true
  pgrep -a loopback-relay > "$1/host-relays-$2.txt" || true
  adb shell cat /proc/net/dev > "$1/netdev-$2.txt"
}

# The app's listening TCP ports and the UDP sockets its main process holds, read while the page is open.
sockets() {
  local uid pid
  uid=$(adb shell "pm list packages -U $APP" | tr -d '\r' | sed -n 's/.*uid://p')
  adb shell cat /proc/net/tcp /proc/net/tcp6 | python3 -I -c 'import json, sys
print(json.dumps(sorted({int(f[1].split(":")[1], 16) for f in (l.split() for l in sys.stdin) if len(f) > 7 and f[3] == "0A" and f[7] == sys.argv[1]})))' "$uid" > "$1/listening.json"
  pid=$(adb shell pidof "$APP" | tr -d '\r')
  { echo "pid $pid uid $uid"; adb shell "run-as $APP ls -l /proc/$pid/fd" 2> /dev/null | grep -o 'socket:\[[0-9]*\]' || true
    adb shell cat /proc/net/udp /proc/net/udp6 | awk -v uid="$uid" '$8 == uid'; } > "$1/udp.txt"
}

visit() {
  local round=$1 arm=$2 dir="$OUT/$1-$2" pkg prefixes t0 t1 got
  mkdir -p "$dir"
  case $arm in
    relay | own) pkg=$APP prefixes="$APP $WEBVIEW" ;;
    chrome) pkg=$CHROME prefixes=$CHROME ;;
    compose) pkg=$COMPOSE prefixes=$COMPOSE ;;
  esac
  for p in "$APP" "$COMPOSE" "$CHROME"; do adb shell am force-stop "$p"; done
  adb shell pm clear "$pkg" > /dev/null
  [[ $arm == chrome ]] && { adb shell pm grant "$CHROME" android.permission.POST_NOTIFICATIONS || true; }
  if [[ $arm == compose ]]; then
    adb shell "run-as $COMPOSE mkdir -p files"
    adb shell "run-as $COMPOSE sh -c 'cat > files/visit.json'" < "$OUT/compose-visit.json"
  fi
  if [[ $MUTANT == other-network && $arm == "${ARM:-relay}" ]]; then adb shell svc wifi disable; sleep 5; fi
  adb shell ip -4 addr show "$WIFI" 2> /dev/null | grep -oE 'inet [0-9.]+' | cut -d' ' -f2 > "$dir/wifi-address.txt" || true
  # shellcheck disable=SC2086
  touch "$dir/stop" && python3 -I "$ROOT/lab/app-client-cost/sample.py" "$dir/before.jsonl" "$dir/stop" $prefixes
  rm -f "$dir/stop"
  around "$dir" before
  since=$(adb shell date +%s | tr -d '\r')
  # shellcheck disable=SC2086
  python3 -I "$ROOT/lab/app-client-cost/sample.py" "$dir/samples.jsonl" "$dir/stop" $prefixes &
  local sampler=$!
  t0=$(date +%s.%N)
  launch "$arm"
  [[ $arm == relay || $arm == own ]] && { sleep 3; sockets "$dir"; }
  got=$(result "$arm")
  t1=$(date +%s.%N)
  sleep "$LINGER"
  touch "$dir/stop" && wait "$sampler" || true
  around "$dir" after
  adb logcat -d -b events -v epoch -T "$since.000" > "$dir/events.txt" 2>&1 || true
  adb exec-out screencap -p > "$dir/screen.png" || true
  [[ $arm == compose ]] && keep_compose "$round"
  [[ $arm == relay || $arm == own ]] && { adb exec-out run-as "$APP" cat files/relay.log > "$dir/relay.log" 2> /dev/null || true; }
  adb shell am force-stop "$pkg"
  [[ $MUTANT == other-network && $arm == "${ARM:-relay}" ]] && { adb shell svc wifi enable; sleep 10; }
  printf '{"order": "%s", "t0": %s, "t1": %s, "wifi": "%s", "visit_s": %s, "result": %s}\n' "$ORDER" "$t0" "$t1" "$WIFI" \
    "$(python3 -I -c 'import sys; print(round(float(sys.argv[2]) - float(sys.argv[1]), 1))' "$t0" "$t1")" "$got" > "$dir/visit.json"
  echo "round $round $arm: $(head -c 200 "$dir/visit.json")"
}

for round in $(seq "$ROUNDS"); do
  ORDER=$(python3 -I -c "import random, sys; a = sys.argv[2].split(); random.Random(20261226 + int(sys.argv[1])).shuffle(a); print(' '.join(a))" \
    "$round" "${ARMS:-relay own chrome compose}")
  for arm in $ORDER; do visit "$round" "$arm"; done
done

(cd "$ROOT" && node lab/compose-app/verdict.mjs "$OUT/compose" android) > "$OUT/compose-verdict.jsonl" || true
python3 -I "$HERE/visits.py" "$OUT" "$SBND" > "$OUT/rows.jsonl" 2> "$OUT/verdict.json" || true
echo "minutes=$(( ($(date +%s) - started + 59) / 60 ))" | tee -a "$OUT/device-arms.txt"
cat "$OUT/verdict.json"
