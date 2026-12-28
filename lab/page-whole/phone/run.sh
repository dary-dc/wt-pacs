#!/usr/bin/env bash
# The sitting of docs/app/evidence/links-on-a-phone.md §Protocol on one device: a warm visit of each arm, uncounted, then
# ROUNDS rounds in a seeded order, each arm's two visits (whole, cost) in OUT/<round>-<arm>-<visit>/; then OUT/rows.jsonl.
#   lab/page-whole/phone/run.sh SERIES.sbnd METADATA.json KIT_DIR    KIT_DIR from build.sh
#   ADDR= the laptop's address the device reaches (a phone: the laptop's on its Wi-Fi; default the emulator's 10.0.2.2);
#   BROWSER= the browser's package (com.chrome.beta); SITTING=links (the arms) or debug (release beside debug);
#   ROUNDS (5); BYTES the cost visit's bytes (2^30); CAPTURE= an interface tshark captures the server's side on (none);
#   series-server built --release; adb, python3 on PATH; PYTHON= a python with the `perfetto` package, for the frames.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND="$(realpath "$1")" METADATA="$(realpath "$2")" KIT="$(realpath "$3")"
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ADDR=${ADDR:-10.0.2.2} BROWSER=${BROWSER:-com.chrome.beta} SITTING=${SITTING:-links} ROUNDS=${ROUNDS:-5} BYTES=${BYTES:-1073741824}
CAPTURE=${CAPTURE:-}
# A channel used for nothing else, never the owner's own browser: docs/app/evidence/links-on-a-phone.md §Arms.
[[ $BROWSER =~ ^(com\.chrome\.(beta|dev|canary)|org\.chromium\.chrome)$ ]] || { echo "refused: BROWSER=$BROWSER — com.chrome.beta, dev, canary or org.chromium.chrome"; exit 2; }
APP=net.wtpacs.pagewhole
SERVER_PORT=4433 PAGE_PORT=8765 COLLECT_PORT=8766 APP_ORIGIN=http://127.0.0.1:47200
# s: the sampler's period, the visit's idle after its cine, and how long a visit may take.
PERIOD=0.5 IDLE=30 DEADLINE=600
# The sensitivity arm's known cost: processor ms each second, MiB held.
BURN_MS_PER_S=100 BURN_MIB=64
BIN="${CARGO_TARGET_DIR:-$ROOT/target}/release"
BIND=$([[ $ADDR == 10.0.2.2 ]] && echo 127.0.0.1 || echo "$ADDR")
case $SITTING in
  links) ARMS=${ARMS:-journal port ws wt burn browser} ;;
  debug) ARMS=${ARMS:-journal debug} ;;
  *) echo "refused: SITTING=$SITTING — links or debug"; exit 2 ;;
esac
DEV=/data/local/tmp/route-a-kit
PIDS=()
cleanup() {
  kill "${PIDS[@]}" 2> /dev/null || true
  adb shell "touch $DEV/stop; svc power stayon false; settings put system screen_brightness_mode 1" > /dev/null 2>&1 || true
  adb shell am clear-debug-app > /dev/null 2>&1 || true
}
trap cleanup EXIT

d() { adb shell "$@" | tr -d '\r'; }
{
  echo "emulator=$(d getprop ro.kernel.qemu) model=$(d getprop ro.product.model) sdk=$(d getprop ro.build.version.sdk)"
  echo "abi=$(d getprop ro.product.cpu.abi) clk_tck=$(d getconf CLK_TCK) page_size=$(d getconf PAGESIZE)"
  d cat /proc/meminfo | grep -E '^(MemTotal|MemAvailable|SwapTotal):' | tr -s ' ' | tr '\n' ' '; echo
  echo "lmk: $(d getprop | grep -E 'lmk|lowmemorykiller' | tr '\n' ' ')"
  echo "refresh: $(d dumpsys display | grep -oE 'refreshRate=[0-9.]+|renderFrameRate [0-9.]+' | sort -u | tr '\n' ' ')"
  echo "screen: $(d wm size) $(d wm density)"
  WEBVIEW=$(d dumpsys webviewupdate | sed -n 's/.*Current WebView package (name, version): (\([^,]*\), \(.*\))/\1 \2/p')
  echo "webview=$WEBVIEW"
  echo "browser=$BROWSER $(d dumpsys package "$BROWSER" | grep -m1 versionName | tr -d ' ')"
  echo "sitting=$SITTING rounds=$ROUNDS bytes=$BYTES period_s=$PERIOD idle_s=$IDLE burn_ms_per_s=$BURN_MS_PER_S burn_mib=$BURN_MIB"
  echo "kit: $(tr '\n' ' ' < "$KIT/sums.txt")"
} | tee "$OUT/device.txt"
WEBVIEW=$(sed -n 's/^webview=\([^ ]*\).*/\1/p' "$OUT/device.txt")

# The one server every arm dials, off the device: raw QUIC for the app's links, WebTransport for the page's own.
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$OUT/key.pem" -out "$OUT/cert.pem" -days 2 -nodes \
  -subj '/CN=localhost' -addext 'basicConstraints=critical,CA:FALSE' -addext 'keyUsage=critical,digitalSignature' \
  -addext 'extendedKeyUsage=serverAuth' -addext "subjectAltName=DNS:localhost,IP:127.0.0.1,IP:$ADDR" 2> /dev/null
"$BIN/series-server" --port "$SERVER_PORT" --series "$SBND" --raw-quic --cert-pem "$OUT/cert.pem" --key-pem "$OUT/key.pem" \
  --allow-origin "$APP_ORIGIN" --allow-origin "http://$ADDR:$PAGE_PORT" > "$OUT/server.out" 2> "$OUT/server.log" &
PIDS+=($!)
until grep -q '^cert_sha256=' "$OUT/server.out"; do kill -0 "${PIDS[-1]}" || { cat "$OUT/server.log"; exit 1; }; sleep 0.2; done
hash=$(sed -n 's/^cert_sha256=//p' "$OUT/server.out")
printf '{"wt_url": "https://%s:%s/", "cert_sha256": "%s"}\n' "$ADDR" "$SERVER_PORT" "$hash" > "$OUT/transport.json"

python3 -I "$HERE/collect.py" "$OUT/posted" --bind "$BIND" --port "$COLLECT_PORT" > "$OUT/collect.out" 2> "$OUT/collect.log" &
PIDS+=($!)
python3 -I "$HERE/page.py" "$ROOT" "$ADDR" "$COLLECT_PORT" --port "$PAGE_PORT" --bind "$BIND" --metadata "$METADATA" \
  --transport "$OUT/transport.json" > "$OUT/page.out" 2> "$OUT/page.log" &
PIDS+=($!)
until grep -q '^port=' "$OUT/collect.out" && grep -q '^port=' "$OUT/page.out"; do sleep 0.2; done
POST="http://$ADDR:$COLLECT_PORT"

adb install -r "$KIT/page-whole.apk" > /dev/null
adb shell mkdir -p "$DEV"
adb push "$HERE/sample.sh" "$DEV/" > /dev/null
# The browser as a second use finds it: no first-run screens, the page's origin a secure one, never cleared; its DevTools
# on the kit's own socket, never the `chrome_devtools_remote` every Chrome channel opens.
BROWSER_SOCKET=wtpacs_kit_devtools_remote
adb shell "echo '_ --disable-fre --no-default-browser-check --no-first-run --remote-debugging-socket-name=$BROWSER_SOCKET --unsafely-treat-insecure-origin-as-secure=http://$ADDR:$PAGE_PORT' > /data/local/tmp/chrome-command-line"
adb shell am set-debug-app --persistent "$BROWSER"
adb shell pm grant "$BROWSER" android.permission.POST_NOTIFICATIONS 2> /dev/null || true
# One screen for every arm: brightness fixed, kept on, upright.
adb shell "settings put system screen_brightness_mode 0; settings put system screen_brightness 128; svc power stayon true;
  settings put system accelerometer_rotation 0; settings put system user_rotation 0; input keyevent KEYCODE_WAKEUP; wm dismiss-keyguard"

# The viewer's query: post its lab result, the scroll after the fill, then 10 s of cine.
whole_query() { echo "post=$POST/$1/&trace=sawtooth-filled&cine=10"; }
cost_query() { echo "arm=$1&decode=1&bytes=$BYTES"; }

pattern() {
  case $1 in
    browser) echo "${BROWSER//./\\.}" ;;
    *) echo "${APP//./\\.}|${WEBVIEW//./\\.}" ;;
  esac
}

# Non-app windows over the screen (a dialog left by another app), closed by Back: their count is kept.
dialog() {
  local tries
  for tries in 0 1 2 3; do
    adb shell dumpsys window windows | grep -qE 'Window\{[0-9a-f]+ u0 (android|Application Not Responding|.*Error)\}' ||
      { echo "$tries"; return; }
    adb shell input keyevent KEYCODE_BACK; sleep 1
  done
  echo "still there"
}

thermal() {
  printf '{"status": "%s", "battery_c": "%s"}' "$(d dumpsys thermalservice | sed -n 's/^Thermal Status: //p' | head -1)" \
    "$(d dumpsys battery | sed -n 's/^ *temperature: //p' | head -1)"
}

app_file() { adb exec-out cat "/sdcard/Android/data/$APP/files/$1" 2> /dev/null || true; }

wait_app_file() {
  local got
  for _ in $(seq "$2"); do
    got=$(app_file "$1")
    [[ $got == '{'* ]] && { echo "$got"; return; }
    sleep 1
  done
  echo '{"timeout": true}'
}

wait_posted() {
  for _ in $(seq "$2"); do
    [[ -f $OUT/posted/$1/result.json ]] && { echo true; return; }
    sleep 1
  done
  echo false
}

socket_of() {
  case $1 in
    browser) echo "$BROWSER_SOCKET" ;;
    *) echo "webview_devtools_remote_$(d pidof "$APP")" ;;
  esac
}

launch() {
  local arm=$1 visit=$2 id=$3 link extra=() query
  [[ $visit == whole ]] && query=$(whole_query "$id")
  case $arm in
    browser)
      [[ $visit == cost ]] && query=$(cost_query wt)
      local page=$([[ $visit == whole ]] && echo /client/viewer/index.html || echo /lab/link-total-cost/index.html)
      d "echo T0 \$(date +%s%3N); am start -W -a android.intent.action.VIEW -p $BROWSER -d 'http://$ADDR:$PAGE_PORT$page?$query'" ;;
    *)
      link=$(case $arm in port | ws | wt) echo "$arm" ;; *) echo app ;; esac)
      [[ $visit == cost ]] && query=$(cost_query "$(case $arm in port | ws | wt) echo "$arm" ;; *) echo journal ;; esac)")
      [[ $arm == burn ]] && extra+=(--ei burnMsPerS "$BURN_MS_PER_S" --ei burnMiB "$BURN_MIB")
      [[ -n ${HEIGHT_PX:-} ]] && extra+=(--ei heightPx "$HEIGHT_PX")
      d "echo T0 \$(date +%s%3N); am start -W -S -n $APP/.MainActivity --es visit $visit --es link $link --es query '$query' \
        --es post $POST --es wt_url https://$ADDR:$SERVER_PORT/ --es cert_sha256 $hash ${extra[*]}" ;;
  esac
}

visit() {
  local round=$1 arm=$2 visit=$3 id="$1-$2-$3" dir="$OUT/$1-$2-$3" pkg trace tshark=
  mkdir -p "$dir"
  pkg=$([[ $arm == browser ]] && echo "$BROWSER" || echo "$APP")
  adb shell am force-stop "$APP"; adb shell am force-stop "$BROWSER"
  # The two builds' keys differ: each debug-sitting visit installs its own afresh.
  if [[ $SITTING == debug ]]; then
    adb uninstall "$APP" > /dev/null || true
    adb install "$KIT/$([[ $arm == debug ]] && echo page-whole-debug.apk || echo page-whole.apk)" > /dev/null
  fi
  adb shell "rm -f /sdcard/Android/data/$APP/files/*" 2> /dev/null || true
  # Each visit starts cool: thermal status 0 and the battery under 38 °C, waited for up to 5 minutes.
  local waited=0
  while (( waited < 300 )) && ! thermal | python3 -I -c 'import json, sys; t = json.load(sys.stdin)
sys.exit(0 if t["status"] in ("0", "") and float(t["battery_c"] or 0) < 380 else 1)'; do sleep 10; waited=$((waited + 10)); done
  echo "{\"dialog_backs\": \"$(dialog)\", \"cooled_s\": $waited, \"before\": $(thermal)}" > "$dir/state.json"
  adb shell input keyevent KEYCODE_WAKEUP
  sleep 5
  adb shell "rm -f $DEV/stop"
  if [[ $visit == whole ]]; then
    trace=$(adb shell "perfetto --txt -c - -o /data/misc/perfetto-traces/kit.pftrace --background" < "$HERE/frames.pbtxt" | tr -d '\r' | tail -1)
  fi
  if [[ -n $CAPTURE ]]; then
    # tshark as root cannot write into a work tree it does not own: its own folder, the capture moved after.
    CAP=$(mktemp -d) && chmod 777 "$CAP"
    sudo sh -c 'tshark -q -i "$1" -f "udp port $2" -w "$3/server.pcap" > "$3/tshark.log" 2>&1 & echo $!' - "$CAPTURE" "$SERVER_PORT" "$CAP" > "$dir/tshark.pid"
    sleep 2
  fi
  adb shell "sh $DEV/sample.sh $DEV/stop $PERIOD '$(pattern "$arm")'" > "$dir/samples.txt" &
  local sampler=$!
  # shellcheck disable=SC2046
  python3 -I "$ROOT/lab/app-client-cost/sample.py" "$dir/pss.jsonl" "$dir/pss-stop" $(pattern "$arm" | tr '|' ' ' | tr -d '\\') &
  local pss=$!
  launch "$arm" "$visit" "$id" > "$dir/launch.txt"
  local socket result
  socket=$(socket_of "$arm")
  case $visit in
    whole)
      echo "{\"posted\": $(wait_posted "$id" "$DEADLINE")}" > "$dir/result.json"
      sleep "$IDLE" ;;
    cost)
      if [[ $arm == browser ]]; then
        python3 -I "$HERE/cdp.py" "$ROOT" "$socket" "$pkg" read "globalThis.__linkCost ? JSON.stringify(__linkCost) : null" "$DEADLINE" > "$dir/result.json"
      else
        wait_app_file cost.json "$DEADLINE" > "$dir/result.json"
      fi ;;
  esac
  [[ $arm == browser ]] && { python3 -I "$HERE/cdp.py" "$ROOT" "$socket" "$pkg" package > "$dir/package.json" 2> /dev/null || true; }
  adb shell "touch $DEV/stop"; touch "$dir/pss-stop"
  wait "$sampler" "$pss" || true
  python3 -I "$HERE/cdp.py" "$ROOT" "$socket" "$pkg" view > "$dir/view.json" 2> /dev/null || echo '{}' > "$dir/view.json"
  if [[ $arm != browser ]]; then
    adb shell "am start -n $APP/.MainActivity --es step carried" > /dev/null
    wait_app_file step-carried.json 20 > "$dir/carried.json"
    app_file relay.log | grep -E ' session [0-9]+ (opened|ended)' | tail -40 > "$dir/relay.log" || true
    app_file events.json > "$dir/events.json"
  fi
  [[ -n ${trace:-} ]] && { adb shell kill -TERM "$trace" 2> /dev/null || true; sleep 3; adb pull /data/misc/perfetto-traces/kit.pftrace "$dir/frames.pftrace" > /dev/null 2>&1 || true; }
  if [[ -n $CAPTURE ]]; then
    sudo kill -INT "$(cat "$dir/tshark.pid")" || true; sleep 2
    sudo chmod a+r "$CAP"/* || true; cp "$CAP/server.pcap" "$CAP/tshark.log" "$dir/" || true; tshark=1
    # The ALPN each client offered the server: the wire's side of the proof.
    tshark -r "$dir/server.pcap" -Y 'tls.handshake.type == 1' -T fields -e tls.handshake.extensions_alpn_str 2> /dev/null | sort | uniq -c |
      python3 -I -c 'import json, sys; print(json.dumps({l.split()[1]: int(l.split()[0]) for l in sys.stdin if len(l.split()) > 1}))' > "$dir/alpn.json" || true
  fi
  # The page's storage and cache emptied for the next visit, outside this one's count: §Fairness.
  python3 -I "$HERE/cdp.py" "$ROOT" "$socket" "$pkg" clear "$([[ $arm == browser ]] && echo "http://$ADDR:$PAGE_PORT" || echo "$APP_ORIGIN")" \
    > "$dir/cleared.json" 2>&1 || true
  adb shell am force-stop "$pkg"
  echo "{\"after\": $(thermal), \"captured\": \"$tshark\"}" > "$dir/state-after.json"
  echo "round $round $arm $visit: $(head -c 160 "$dir/result.json")"
}

# The browser's canvas sets the web view's: its page's height in device pixels, read in its warm visit.
for arm in $([[ " $ARMS " == *" browser "* ]] && echo browser) ${ARMS//browser/}; do
  visit 0 "$arm" whole
  if [[ $arm == browser ]]; then
    HEIGHT_PX=$(python3 -I -c 'import json, sys; v = json.load(open(sys.argv[1])); print(round(v["h"] * v["dpr"]) if "h" in v else "")' "$OUT/0-browser-whole/view.json")
    echo "height_px=$HEIGHT_PX" >> "$OUT/device.txt"
  fi
  visit 0 "$arm" cost
done
python3 -I -c 'import json, sys; print(json.dumps(json.load(open(sys.argv[1]))))' "$OUT/0-browser-whole/view.json" > /dev/null 2>&1 ||
  echo "no browser view read: the web view keeps its own height" >> "$OUT/device.txt"
for round in $(seq "$ROUNDS"); do
  for v in $(python3 -I -c "import random, sys; r = random.Random(20261227 + int(sys.argv[1]))
print(*r.sample([f'{a}:{v}' for a in sys.argv[2].split() for v in ('whole', 'cost')], 2 * len(sys.argv[2].split())))" "$round" "$ARMS"); do
    visit "$round" "${v%%:*}" "${v#*:}"
  done
done
for f in "$OUT"/*-whole/frames.pftrace; do
  [[ -f $f ]] || continue
  pkg=$([[ $f == *-browser-whole/* ]] && echo "$BROWSER" || echo "$APP")
  # The trace processor's first start prints its download on stdout: the JSON is the last line.
  ${PYTHON:-python3} "$HERE/frames.py" "$f" "$pkg" 2> "$(dirname "$f")/frames.log" | tail -n 1 > "$(dirname "$f")/frames.json" || true
done
python3 -I "$HERE/read.py" "$OUT" "$METADATA" > "$OUT/rows.jsonl" 2> "$OUT/table.txt" || true
cat "$OUT/table.txt"
