#!/usr/bin/env bash
# The three arms of docs/app/evidence/client-cost-emulated.md on the booted emulator, ROUNDS rounds in a seeded order,
# each visit's samples and result in OUT/<round>-<arm>/.
#   lab/app-client-cost/run.sh KEPT_ROOT COMPOSE_ROOT SERIES.sbnd METADATA.json COMPOSE_APK
#   KEPT_ROOT: claude/app-trial-no-socket, its series-server, loopback-relay and page transports built; COMPOSE_ROOT:
#   claude/app-trial-compose, its series-server built; GRADLE= the gradle command; adb on PATH
#   KEPT_APK= the page kept's APK built already (else built here); ADDR= where the device reaches this host's UDP (the
#   emulator's 10.0.2.2, a phone's laptop on its Wi-Fi); KEPT_RELAY= the relay the page kept dials (adb reverse's
#   127.0.0.1 unless set; empty: its built-in one); CHROME= the browser's package, cleared every visit, needed on a
#   phone: docs/app/evidence/client-cost-emulated.md §On a phone
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
KEPT_ROOT="$(cd "$1" && pwd)" COMPOSE_ROOT="$(cd "$2" && pwd)" SBND="$(realpath "$3")" METADATA="$(realpath "$4")"
COMPOSE_APK="$(realpath "$5")"
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-7}"
DEVTOOLS_PY=(python3 -I "$HERE/../phone/devtools.py" --adb adb --port 9222)
KEPT=net.wtpacs.viewershell COMPOSE=net.wtpacs.composeapp ADDR=${ADDR:-10.0.2.2}
CHROME=$("${DEVTOOLS_PY[@]}" ${CHROME:+--package "$CHROME"} package)
LINGER=15 DEADLINE=420 PAGE_PORT=8765 BROWSER_WT_PORT=4434 COMPOSE_PORT=4435
PAGE="/client/viewer/index.html?check=1&deadline=300"

adb shell settings put global hide_error_dialogs 1
WEBVIEW=$(adb shell dumpsys webviewupdate | grep -m1 -i 'current webview package' | grep -oE '\([a-z][a-z0-9_]*(\.[a-z0-9_]+)+' | head -1 | tr -d '(')
{
  echo "webview=$WEBVIEW"
  echo "clk_tck=$(adb shell getconf CLK_TCK | tr -d '\r')"
  adb shell cat /proc/meminfo | head -1
  adb shell dumpsys package "$CHROME" | grep -m1 versionName
  adb shell dumpsys package "$WEBVIEW" | grep -m1 versionName
} | tee "$OUT/device-arms.txt"

PIDS=()
trap 'kill "${PIDS[@]}" 2>/dev/null || true; adb reverse --remove-all || true; adb shell am clear-debug-app || true
  adb shell settings delete global hide_error_dialogs || true' EXIT

# K: the shell's host and app as lab/viewer-shell/android/run.sh makes them, LINK=messages.
ROOT=$KEPT_ROOT
source "$KEPT_ROOT/lab/viewer-shell/serve.sh"
LINK=port serve "$SBND" "$METADATA" "$OUT/host-kept"
PIDS+=("${SERVED[@]}")
adb reverse "tcp:$RELAY_PORT" "tcp:$RELAY_PORT"
KEPT_RELAY=${KEPT_RELAY-ws://127.0.0.1:$RELAY_PORT/}
mkdir -p "$OUT/drive" && cp "$KEPT_ROOT/lab/viewer-shell/drive.js" "$OUT/drive/"
if [[ -z ${KEPT_APK:-} ]]; then
  (cd "$KEPT_ROOT/lab/viewer-shell/android" && SITE="$SITE" DRIVE="$OUT/drive" $GRADLE assembleDebug)
  KEPT_APK="$KEPT_ROOT/lab/viewer-shell/android/app/build/outputs/apk/debug/app-debug.apk"
fi
adb install -r "$KEPT_APK" >/dev/null

# B: the same page tree in Chrome from localhost (a secure context), its frames by WebTransport to a server of its own that
# admits that origin.
B="$OUT/host-browser" && mkdir -p "$B"
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$B/key.pem" -out "$B/cert.pem" -days 2 -nodes \
  -subj '/CN=localhost' -addext 'basicConstraints=critical,CA:FALSE' -addext 'keyUsage=critical,digitalSignature' \
  -addext 'extendedKeyUsage=serverAuth' -addext "subjectAltName=DNS:localhost,IP:127.0.0.1,IP:$ADDR" 2>/dev/null
hash="$(openssl x509 -in "$B/cert.pem" -outform DER | openssl dgst -sha256 | awk '{print $NF}')"
"$KEPT_ROOT/target/release/series-server" --port "$BROWSER_WT_PORT" --series "$SBND" --cert-pem "$B/cert.pem" --key-pem "$B/key.pem" \
  --allow-origin "http://localhost:$PAGE_PORT" \
  >"$B/server.out" 2>"$B/server.log" &
PIDS+=($!)
until grep -q '^cert_sha256=' "$B/server.out"; do kill -0 "${PIDS[-1]}" || { cat "$B/server.log"; exit 1; }; sleep 0.2; done
printf '{"wt_url": "https://%s:%s/", "cert_sha256": "%s", "client": "ts"}\n' "$ADDR" "$BROWSER_WT_PORT" "$hash" >"$B/transport.json"
python3 -I "$HERE/page_host.py" "$KEPT_ROOT" "$ADDR" --port "$PAGE_PORT" --metadata "$METADATA" --transport "$B/transport.json" \
  >"$B/page.out" 2>"$B/page.log" &
PIDS+=($!)
until grep -q '^port=' "$B/page.out"; do kill -0 "${PIDS[-1]}" || { cat "$B/page.log"; exit 1; }; sleep 0.2; done
adb reverse "tcp:$PAGE_PORT" "tcp:$PAGE_PORT"
adb shell "echo '_ --disable-fre --no-default-browser-check --no-first-run' > /data/local/tmp/chrome-command-line"
adb shell am set-debug-app --persistent "$CHROME"

# C: the Compose app's server, on a port of its own beside K's.
ROOT=$COMPOSE_ROOT
source "$COMPOSE_ROOT/lab/compose-app/serve.sh"
SERVER_PORT=$COMPOSE_PORT
mkdir -p "$OUT/compose"
serve "$SBND" "$METADATA" "$OUT/compose" "$ADDR"
PIDS+=("$SERVED")
adb install -r "$COMPOSE_APK" >/dev/null

# Waits up to $3 s for the app $1's files/$2 and prints it, else "null".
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
    kept) adb shell "am start -W -n $KEPT/.MainActivity --es page '$PAGE' --es visit check --es link messages${KEPT_RELAY:+ --es relay $KEPT_RELAY}" >/dev/null ;;
    compose) adb shell "am start -W -n $COMPOSE/.MainActivity --es visit plain" >/dev/null ;;
    browser) adb shell "am start -W -a android.intent.action.VIEW -d 'http://localhost:$PAGE_PORT$PAGE' -n $CHROME/com.google.android.apps.chrome.Main" >/dev/null ;;
  esac
}

result() {
  case $1 in
    kept) app_file "$KEPT" check.json "$DEADLINE" ;;
    compose) app_file "$COMPOSE" done-plain.json "$DEADLINE" >/dev/null; app_file "$COMPOSE" plain.json 1 ;;
    browser) "${DEVTOOLS_PY[@]}" --package "$CHROME" forward; python3 -I "$HERE/browser.py" "$KEPT_ROOT" "$DEADLINE" ;;
  esac
}

# The Compose visit's files where its verdict.mjs reads them.
keep_compose() {
  local dir="$OUT/compose/$1-plain"
  mkdir -p "$dir"
  for f in plain.json first.rgba first.samples jump.rgba jump.samples scroll.rgba scroll.samples; do
    adb exec-out run-as "$COMPOSE" cat "files/$f" >"$dir/$f" 2>/dev/null || rm -f "$dir/$f"
  done
}

visit() {
  local round=$1 arm=$2 dir="$OUT/$1-$2" pkg prefixes t0 got
  mkdir -p "$dir"
  case $arm in
    kept) pkg=$KEPT prefixes="$KEPT $WEBVIEW" ;;
    compose) pkg=$COMPOSE prefixes=$COMPOSE ;;
    browser) pkg=$CHROME prefixes=$CHROME ;;
  esac
  for p in "$KEPT" "$COMPOSE" "$CHROME"; do adb shell am force-stop "$p"; done
  adb shell pm clear "$pkg" >/dev/null
  if [[ $arm == browser ]]; then adb shell pm grant "$CHROME" android.permission.POST_NOTIFICATIONS || true; fi
  if [[ $arm == compose ]]; then
    adb shell "run-as $COMPOSE mkdir -p files"
    adb shell "run-as $COMPOSE sh -c 'cat > files/visit.json'" <"$OUT/compose/visit.json"
  fi
  # One sample with the stop already there: what is alive before the launch is not the arm's (costs.py `arms_own`).
  # shellcheck disable=SC2086
  touch "$dir/stop" && python3 -I "$HERE/sample.py" "$dir/before.jsonl" "$dir/stop" $prefixes
  rm -f "$dir/stop"
  since=$(adb shell date +%s | tr -d '\r')
  # shellcheck disable=SC2086
  python3 -I "$HERE/sample.py" "$dir/samples.jsonl" "$dir/stop" $prefixes &
  local sampler=$!
  t0=$(date +%s.%N)
  launch "$arm"
  got=$(result "$arm")
  local done_s
  done_s=$(date +%s.%N)
  sleep "$LINGER"
  if [[ $arm == kept ]]; then
    got=$(app_file "$KEPT" check.json 1)
    grep -q ' session ' "$OUT/host-kept/relay.log" || { echo "the page kept never reached its relay at ${KEPT_RELAY:-its built-in address}; nothing counted" >&2; exit 1; }
  fi
  touch "$dir/stop" && wait "$sampler" || true
  # The system's kills and the processes' deaths before the arm is stopped: costs.py `kills`.
  adb logcat -d -b events -v epoch -T "$since.000" >"$dir/events.txt" 2>&1 || true
  adb exec-out screencap -p >"$dir/screen.png" || true
  if [[ $arm == compose ]]; then keep_compose "$round" && cp "$dir/screen.png" "$OUT/compose/$round-plain/"; fi
  adb shell dumpsys meminfo -c >"$dir/meminfo-last.txt" || true
  adb shell am force-stop "$pkg"
  printf '{"order": "%s", "visit_s": %s, "result": %s}\n' "$ORDER" "$(python3 -I -c 'import sys; print(round(float(sys.argv[2]) - float(sys.argv[1]), 1))' "$t0" "$done_s")" "$got" >"$dir/visit.json"
  echo "round $round $arm: $(head -c 240 "$dir/visit.json")"
}

for round in $(seq "$ROUNDS"); do
  ORDER=$(python3 -I -c "import random, sys; a = ['kept', 'compose', 'browser']; random.Random(20261224 + int(sys.argv[1])).shuffle(a); print(' '.join(a))" "$round")
  for arm in $ORDER; do visit "$round" "$arm"; done
done
