#!/usr/bin/env bash
# The visits of docs/app/evidence/page-whole-android.md §Protocol on the booted emulator, rows appended to OUT/rows.jsonl.
#   lab/page-whole/android/run.sh SERIES.sbnd METADATA.json    adb on PATH, sudo (iptables); GRADLE= the gradle command;
#   series-server built --release, app/jniLibs/<abi>/libloopback_relay.so, client/transport/ts/dist built. ROUNDS (3);
#   VISITS= a list of visits run once in that order in place of the rounds (a mutant's run).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SBND=$1 METADATA=$2
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
PKG=net.wtpacs.pagewhole
SERVER_PORT=4433
RULE=(INPUT -p udp --dport "$SERVER_PORT" -j DROP)
BIN="${CARGO_TARGET_DIR:-$ROOT/target}/release"

openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$OUT/key.pem" -out "$OUT/cert.pem" -days 2 -nodes \
  -subj '/CN=localhost' -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1,IP:10.0.2.2' 2>/dev/null
"$BIN/series-server" --port "$SERVER_PORT" --series "$SBND" --raw-quic --websocket --cert-pem "$OUT/cert.pem" \
  --key-pem "$OUT/key.pem" > "$OUT/server.out" 2> "$OUT/server.log" &
SERVER=$!
# Waited on, so a next run finds the port free.
trap 'kill $SERVER 2>/dev/null || true; wait $SERVER 2>/dev/null || true; sudo iptables -D "${RULE[@]}" 2>/dev/null || true' EXIT
until grep -q '^cert_sha256=' "$OUT/server.out"; do kill -0 $SERVER; sleep 0.2; done
hash=$(sed -n 's/^cert_sha256=//p' "$OUT/server.out")

# The page's files as the product's host serves them (server/dev-server.py), its series and the transport file the
# app completes with the relay's ws_url.
SITE="$OUT/site"
rm -rf "$SITE" && mkdir -p "$SITE/series" "$SITE/wt" "$OUT/lab"
{ git -C "$ROOT" ls-files client lab/viewer lab/frame-clock | grep -E '\.(js|html|css|wasm|sha256)$' | grep -vE '^client/(contract|native)/|\.test\.'
  echo client/transport/ts/dist/ws-session.js; } | tar -C "$ROOT" -cf - -T - | tar -C "$SITE" -xf -
cp "$METADATA" "$SITE/series/metadata"
printf '{"wt_url": "https://10.0.2.2:%s/", "cert_sha256": "%s"}\n' "$SERVER_PORT" "$hash" > "$SITE/wt/dev-transport.json"
cp "$ROOT/lab/viewer-shell/drive.js" "$OUT/lab/"
(cd "$HERE" && SITE="$SITE" LAB="$OUT/lab" $GRADLE assembleDebug)
adb install -r "$HERE/app/build/outputs/apk/debug/app-debug.apk" > /dev/null

file() { adb exec-out cat "/sdcard/Android/data/$PKG/files/$1" 2>/dev/null || true; }

# Waits up to $2 seconds for files/$1.json and prints it, else the events so far as a timeout.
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

# The loopback WebSocket, the link this protocol measured.
start() { adb shell "am start -W -S -n $PKG/.MainActivity --es visit $1 --es link ws" > /dev/null; }
ask() { adb shell "am start -n $PKG/.MainActivity --es step $1" > /dev/null; wait_for "step-$1" 40; }

# The default network's transport once it is $1, or after 30 s: lab/session-survival/emulator_networks.py.
default_is() {
  python3 -I -c "import json, sys; sys.path.insert(0, sys.argv[1]); import emulator_networks as e
s, w = e.wait_for('adb', sys.argv[2], 30); print(json.dumps({'default': e.default_transport(s), 'waited_s': w}))" \
    "$ROOT/lab/session-survival" "$1"
}

# What another user (adb's shell, uid 2000) is answered at the app's two doors while the page is open.
doors() {
  local uid ports page relay
  uid=$(adb shell "pm list packages -U $PKG" | tr -d '\r' | sed -n 's/.*uid://p')
  ports=$(adb shell cat /proc/net/tcp /proc/net/tcp6 | python3 -I -c 'import sys
print(*sorted({int(f[1].split(":")[1], 16) for f in (l.split() for l in sys.stdin) if len(f) > 7 and f[3] == "0A" and f[7] == sys.argv[1]}), sep="\n")' "$uid")
  relay=$(grep -vx 47200 <<<"$ports" | head -1)
  page() { adb shell "printf 'GET $1 HTTP/1.1\r\nHost: 127.0.0.1\r\n${2:-}\r\n' | timeout 5 nc 127.0.0.1 47200 | head -1" | tr -d '\r'; }
  upgrade() { adb shell "printf 'GET /$1 HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: Upgrade\r\nUpgrade: websocket\r\nSec-WebSocket-Version: 13\r\nSec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\n\r\n' | timeout 5 nc 127.0.0.1 $relay | head -1" | tr -d '\r'; }
  printf '{"uid": "%s", "listening": "%s", "page": "%s", "transport": "%s", "wrong_cookie": "%s", "relay_no_key": "%s", "relay_wrong_key": "%s"}' \
    "$uid" "$(tr '\n' ' ' <<<"$ports")" "$(page /client/viewer/index.html)" "$(page /wt/dev-transport.json)" \
    "$(page /wt/dev-transport.json 'Cookie: key=0\r\n')" "$(upgrade '?ask=fill:0-1')" "$(upgrade '?key=0&ask=fill:0-1')"
}

# The system's network rules for the app's uid, as JSON lines: its process state and what blocks it (dumpsys netpolicy).
policy() {
  local uid
  uid=$(adb shell "pm list packages -U $PKG" | tr -d '\r' | sed -n 's/.*uid://p')
  adb shell dumpsys netpolicy | tr -d '\r' > "$OUT/netpolicy.txt"
  { grep -iE "uid=$uid\b" "$OUT/netpolicy.txt" | head -10 || true; grep -i background "$OUT/netpolicy.txt" | head -10 || true; } |
    python3 -I -c 'import json, sys; print(json.dumps([l.strip() for l in sys.stdin]))'
}

row() {
  printf '{"round": %s, "visit": "%s", "udp": "%s", "result": %s, "relay_log": %s}\n' "$1" "$2" "$3" "$4" \
    "$(file relay.log | tail -40 | python3 -I -c 'import json, sys; print(json.dumps(sys.stdin.read().splitlines()))')" >> "$OUT/rows.jsonl"
  echo "round $1 $2 udp=$3: $(head -c 240 <<<"$4")"
}

visit() {
  local round=$1 name=$2 udp=${3:-passing} result
  adb shell pm clear "$PKG" > /dev/null
  [[ $udp == dropped ]] && sudo iptables -I "${RULE[@]}"
  start "$name"
  case $name in
    fill | on-demand) result=$(wait_for "$name" 420) ;;
    first) result=$(wait_for first 120) ;;
    return)
      local before back open front home
      before=$(wait_for return 240)
      open=$(doors)
      front=$(policy)
      adb shell input keyevent KEYCODE_HOME
      sleep 30
      home=$(policy)
      sleep 30
      # RETURN_GAP seconds in front before the ask, the reader's look before a first touch; 0 asks at the return itself.
      if (( ${RETURN_GAP:-0} > 0 )); then adb shell "am start -n $PKG/.MainActivity" > /dev/null; sleep "$RETURN_GAP"; fi
      back=$(ask after)
      result=$(printf '{"before": %s, "doors": %s, "gap_s": %s, "policy_front": %s, "policy_home": %s, "after": %s}' \
        "$before" "$open" "${RETURN_GAP:-0}" "$front" "$home" "$back") ;;
    change)
      adb shell am force-stop "$PKG"; adb shell svc wifi enable; default_is WIFI > /dev/null; start first
      local first off s20 on s40
      first=$(wait_for first 120)
      adb shell svc wifi disable; off=$(default_is CELLULAR); s20=$(ask 20)
      adb shell svc wifi enable; on=$(default_is WIFI); s40=$(ask 40)
      result=$(printf '{"first": %s, "off": %s, "slice20": %s, "on": %s, "slice40": %s}' "$first" "$off" "$s20" "$on" "$s40") ;;
  esac
  row "$round" "$name" "$udp" "$result"
  adb shell am force-stop "$PKG"
  [[ $udp == dropped ]] && sudo iptables -D "${RULE[@]}"
  return 0
}

if [[ -n ${VISITS:-} ]]; then
  for v in $VISITS; do visit 1 "$v"; done
  exit 0
fi
for round in $(seq "${ROUNDS:-3}"); do
  # Each round's visits in an order seeded before the run, the UDP arms interleaved with the rest.
  for v in $(python3 -I -c "import random, sys; r = random.Random(20261226 + int(sys.argv[1]))
print(*r.sample(['fill', 'on-demand', 'on-demand:dropped', 'first', 'first:dropped', 'return', 'change'], 7))" "$round"); do
    visit "$round" "${v%%:*}" "$([[ $v == *:dropped ]] && echo dropped || echo passing)"
  done
done
