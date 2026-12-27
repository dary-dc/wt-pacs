#!/usr/bin/env bash
# The trial of docs/app/evidence/shell-react-native.md §Trial on the booted emulator: the plain shell (lab/page-whole/android)
# and the React Native app, the same visits interleaved in a seeded order, rows appended to OUT/rows.jsonl.
#   lab/shells/react-native/android/run.sh SERIES.sbnd METADATA.json    adb on PATH; GRADLE= the gradle command;
#   series-server built --release; libloopback_relay.so for the ABI in both apps' jniLibs; client/transport/ts/dist built;
#   node_modules installed here. ROUNDS (2); VISITS= "arm:visit ..." run once in that order in place of the rounds.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../../.." && pwd)"
PLAIN="$ROOT/lab/page-whole/android"
SBND=$1 METADATA=$2
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
SERVER_PORT=4433
BIN="${CARGO_TARGET_DIR:-$ROOT/target}/release"
declare -A PKG=([plain]=net.wtpacs.pagewhole [react-native]=net.wtpacs.rnshell)

openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$OUT/key.pem" -out "$OUT/cert.pem" -days 2 -nodes \
  -subj '/CN=localhost' -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1,IP:10.0.2.2' 2>/dev/null
"$BIN/series-server" --port "$SERVER_PORT" --series "$SBND" --raw-quic --websocket --cert-pem "$OUT/cert.pem" \
  --key-pem "$OUT/key.pem" > "$OUT/server.out" 2> "$OUT/server.log" &
SERVER=$!
trap 'kill $SERVER 2>/dev/null || true; wait $SERVER 2>/dev/null || true' EXIT
until grep -q '^cert_sha256=' "$OUT/server.out"; do kill -0 $SERVER; sleep 0.2; done
hash=$(sed -n 's/^cert_sha256=//p' "$OUT/server.out")

# One page tree and one transport file for both apps, as the plain shell's run.sh makes them.
SITE="$OUT/site"
rm -rf "$SITE" && mkdir -p "$SITE/series" "$SITE/wt" "$OUT/lab"
{ git -C "$ROOT" ls-files client lab/viewer lab/frame-clock | grep -E '\.(js|html|css|wasm|sha256)$' | grep -vE '^client/(contract|native)/|\.test\.'
  echo client/transport/ts/dist/ws-session.js; } | tar -C "$ROOT" -cf - -T - | tar -C "$SITE" -xf -
cp "$METADATA" "$SITE/series/metadata"
printf '{"wt_url": "https://10.0.2.2:%s/", "cert_sha256": "%s"}\n' "$SERVER_PORT" "$hash" > "$SITE/wt/dev-transport.json"
cp "$ROOT/lab/viewer-shell/drive.js" "$OUT/lab/"
(cd "$PLAIN" && SITE="$SITE" LAB="$OUT/lab" $GRADLE assembleDebug)
(cd "$HERE" && SITE="$SITE" LAB="$OUT/lab" $GRADLE assembleRelease)
declare -A APK=([plain]="$PLAIN/app/build/outputs/apk/debug/app-debug.apk" [react-native]="$HERE/app/build/outputs/apk/release/app-release.apk")
for arm in plain react-native; do
  adb install -r "${APK[$arm]}" > /dev/null
  printf '{"arm": "%s", "apk_bytes": %s, "libs": %s}\n' "$arm" "$(stat -c %s "${APK[$arm]}")" \
    "$(unzip -Z1 "${APK[$arm]}" 'lib/*' | python3 -I -c 'import json, sys; print(json.dumps(sys.stdin.read().split()))')" >> "$OUT/apps.jsonl"
done

pkg=
file() { adb exec-out run-as "$pkg" cat "files/$1" 2>/dev/null || true; }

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

start() { adb shell "am start -W -S -n $pkg/.MainActivity --es visit $1" > /dev/null; }
ask() { adb shell "am start -n $pkg/.MainActivity --es step $1" > /dev/null; wait_for "step-$1" 40; }

default_is() {
  python3 -I -c "import json, sys; sys.path.insert(0, sys.argv[1]); import emulator_networks as e
s, w = e.wait_for('adb', sys.argv[2], 30); print(json.dumps({'default': e.default_transport(s), 'waited_s': w}))" \
    "$ROOT/lab/session-survival" "$1"
}

# The device's UDP sockets (quinn's is not connected, so its remote reads 0), each with its owner: the app's process
# when the socket's inode is among that process's open files.
udp_owner() {
  local uid pid inodes
  uid=$(adb shell "pm list packages -U $pkg" | tr -d '\r' | sed -n 's/.*uid://p')
  pid=$(adb shell pidof "$pkg" | tr -d '\r')
  inodes=$([[ -z $pid ]] || adb shell "run-as $pkg ls -l /proc/$pid/fd" 2>/dev/null | sed -n 's/.*socket:\[\([0-9]*\)\].*/\1/p' | tr '\n' ' ')
  printf '{"app_uid": "%s", "app_pid": "%s", "udp": %s}' "$uid" "$pid" \
    "$(adb shell cat /proc/net/udp /proc/net/udp6 | python3 -I -c 'import json, sys
mine = set(sys.argv[1].split())
print(json.dumps([{"uid": f[7], "local": f[1], "remote": f[2], "in_app_process": f[9] in mine}
                  for f in (l.split() for l in sys.stdin) if len(f) > 9 and f[7].isdigit()]))' "$inodes")"
}

row() {
  printf '{"arm": "%s", "round": %s, "visit": "%s", "result": %s, "relay_log": %s}\n' "$1" "$2" "$3" "$4" \
    "$(file relay.log | tail -40 | python3 -I -c 'import json, sys; print(json.dumps(sys.stdin.read().splitlines()))')" >> "$OUT/rows.jsonl"
  echo "$1 round $2 $3: $(head -c 240 <<<"$4")"
}

visit() {
  local arm=$1 round=$2 name=$3 result
  pkg=${PKG[$arm]}
  adb shell pm clear "$pkg" > /dev/null
  [[ $name == change ]] && { adb shell svc wifi enable; default_is WIFI > /dev/null; }
  start "$name"
  case $name in
    fill | cine) result=$(wait_for "$name" 420) ;;
    return)
      local before owner back
      before=$(wait_for return 240)
      owner=$(udp_owner)
      adb shell input keyevent KEYCODE_HOME
      sleep 60
      back=$(ask after)
      result=$(printf '{"before": %s, "udp_owner": %s, "after": %s}' "$before" "$owner" "$back") ;;
    touch)
      local first back
      first=$(wait_for touch 120)
      # One finger down the picture from slice 1, about 28 slices on (client/viewer/touch.js): a step the page must fetch.
      adb shell input swipe 540 900 540 1500 800
      sleep 3
      back=$(ask after)
      result=$(printf '{"first": %s, "after": %s}' "$first" "$back") ;;
    change)
      local first off s20 on s40
      first=$(wait_for change 120)
      adb shell svc wifi disable; off=$(default_is CELLULAR); s20=$(ask 20)
      adb shell svc wifi enable; on=$(default_is WIFI); s40=$(ask 40)
      result=$(printf '{"first": %s, "off": %s, "slice20": %s, "on": %s, "slice40": %s}' "$first" "$off" "$s20" "$on" "$s40") ;;
  esac
  adb shell am force-stop "$pkg"
  [[ $name == return ]] && result=$(printf '{"visit": %s, "udp_owner_stopped": %s}' "$result" "$(udp_owner)")
  row "$arm" "$round" "$name" "$result"
  return 0
}

if [[ -n ${VISITS:-} ]]; then
  for v in $VISITS; do visit "${v%%:*}" 1 "${v#*:}"; done
  exit 0
fi
for round in $(seq "${ROUNDS:-2}"); do
  # Each visit's two arms back to back, the visits and the arms in an order seeded before the run.
  for v in $(python3 -I -c "import random, sys; r = random.Random(20261226 + int(sys.argv[1]))
print(*[f'{a}:{v}' for v in r.sample(['fill', 'cine', 'return', 'change', 'touch'], 5) for a in r.sample(['plain', 'react-native'], 2)])" "$round"); do
    visit "${v%%:*}" "$round" "${v#*:}"
  done
done
