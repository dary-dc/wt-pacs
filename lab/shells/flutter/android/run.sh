#!/usr/bin/env bash
# The visits of docs/app/evidence/shell-flutter.md §Protocol on the booted emulator, the plain shell and the Flutter app
# interleaved, rows appended to OUT/rows.jsonl.
#   lab/shells/flutter/android/run.sh SERIES.sbnd METADATA.json    in the plain shells' tree; adb and flutter on PATH,
#   sudo; GRADLE= the plain shell's gradle command; series-server built --release; RELAY= libloopback_relay.so for
#   x86_64; client/transport/ts/dist built; the template filled in (flutter create). ROUNDS (2); ARMS (plain flutter);
#   VISITS= a list of visits run once for each arm in place of the rounds (a mutant's run).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
APP="$(cd "$HERE/.." && pwd)"
ROOT="$(cd "$APP/../../.." && pwd)"
PLAIN="$ROOT/lab/page-whole/android"
SBND=$1 METADATA=$2
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
SERVER_PORT=4433
PAGE_PORT=47200
BIN="${CARGO_TARGET_DIR:-$ROOT/target}/release"
declare -A PKGS=([plain]=net.wtpacs.pagewhole [flutter]=net.wtpacs.shell_flutter)

openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$OUT/key.pem" -out "$OUT/cert.pem" -days 2 -nodes \
  -subj '/CN=localhost' -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1,IP:10.0.2.2' 2>/dev/null
"$BIN/series-server" --port "$SERVER_PORT" --series "$SBND" --raw-quic --websocket --cert-pem "$OUT/cert.pem" \
  --key-pem "$OUT/key.pem" > "$OUT/server.out" 2> "$OUT/server.log" &
SERVER=$!
trap 'kill $SERVER 2>/dev/null || true; wait $SERVER 2>/dev/null || true; adb shell svc wifi enable || true' EXIT
until grep -q '^cert_sha256=' "$OUT/server.out"; do kill -0 $SERVER; sleep 0.2; done
hash=$(sed -n 's/^cert_sha256=//p' "$OUT/server.out")

# One page tree for both apps, as the plain shell's run.sh lays it out.
SITE="$OUT/site"
rm -rf "$SITE" && mkdir -p "$SITE/series" "$SITE/wt" "$OUT/lab"
{ git -C "$ROOT" ls-files client lab/viewer lab/frame-clock | grep -E '\.(js|html|css|wasm|sha256)$' | grep -vE '^client/(contract|native)/|\.test\.'
  echo client/transport/ts/dist/ws-session.js; } | tar -C "$ROOT" -cf - -T - | tar -C "$SITE" -xf -
cp "$METADATA" "$SITE/series/metadata"
printf '{"wt_url": "https://10.0.2.2:%s/", "cert_sha256": "%s"}\n' "$SERVER_PORT" "$hash" > "$SITE/wt/dev-transport.json"
cp "$ROOT/lab/viewer-shell/drive.js" "$OUT/lab/"

for arm in ${ARMS:-plain flutter}; do
  case $arm in
    plain)
      mkdir -p "$PLAIN/app/jniLibs/x86_64" && cp "$RELAY" "$PLAIN/app/jniLibs/x86_64/"
      (cd "$PLAIN" && SITE="$SITE" LAB="$OUT/lab" $GRADLE assembleDebug)
      adb install -r "$PLAIN/app/build/outputs/apk/debug/app-debug.apk" > /dev/null ;;
    flutter)
      K="$APP/android/app/src/main/kotlin/net/wtpacs/pagewhole"
      mkdir -p "$K" "$APP/android/app/src/main/jniLibs/x86_64"
      cp "$PLAIN"/app/src/main/kotlin/net/wtpacs/pagewhole/*.kt "$K/"
      cp "$RELAY" "$APP/android/app/src/main/jniLibs/x86_64/"
      grep -q androidx.webkit "$APP/android/app/build.gradle.kts" || cat "$APP/android/app/shell.gradle.kts" >> "$APP/android/app/build.gradle.kts"
      (cd "$APP" && SITE="$SITE" LAB="$OUT/lab" flutter build apk --debug --target-platform android-x64 > "$OUT/flutter-build.log" 2>&1) \
        || { tail -60 "$OUT/flutter-build.log"; exit 1; }
      adb install -r "$APP/build/app/outputs/flutter-apk/app-debug.apk" > /dev/null ;;
  esac
done

file() { adb exec-out run-as "$PKG" cat "files/$1" 2>/dev/null || true; }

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

start() { adb shell "am start -W -S -n $PKG/.MainActivity --es visit $1" > /dev/null; }
ask() { adb shell "am start -n $PKG/.MainActivity --es step $1" > /dev/null; wait_for "step-$1" 40; }

default_is() {
  python3 -I -c "import json, sys; sys.path.insert(0, sys.argv[1]); import emulator_networks as e
s, w = e.wait_for('adb', sys.argv[2], 30); print(json.dumps({'default': e.default_transport(s), 'waited_s': w}))" \
    "$ROOT/lab/session-survival" "$1"
}

uid() { adb shell "pm list packages -U $PKG" < /dev/null | tr -d '\r' | sed -n 's/.*uid://p'; }

# Another user (adb's shell, uid 2000) at every port the app listens on but the page's: the relay's answers 403 without
# the key; a debug Flutter app also listens for its Dart VM service.
doors() {
  local ports u
  u=$(uid)
  ports=$(adb shell cat /proc/net/tcp /proc/net/tcp6 | python3 -I -c 'import sys
print(*sorted({int(f[1].split(":")[1], 16) for f in (l.split() for l in sys.stdin) if len(f) > 7 and f[3] == "0A" and f[7] == sys.argv[1]}), sep="\n")' "$u")
  for p in $(grep -vx "$PAGE_PORT" <<<"$ports"); do
    adb shell "printf 'GET /?ask=fill:0-1 HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: Upgrade\r\nUpgrade: websocket\r\nSec-WebSocket-Version: 13\r\nSec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\n\r\n' | timeout 5 nc 127.0.0.1 $p | head -1" < /dev/null | tr -d '\r' | sed "s|^|$p |"
  done | python3 -I -c 'import json, sys; print(json.dumps({"listening_no_key": sys.stdin.read().splitlines(), "page_no_cookie": sys.argv[1]}))' \
    "$(adb shell "printf 'GET /wt/dev-transport.json HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n' | timeout 5 nc 127.0.0.1 $PAGE_PORT | head -1" < /dev/null | tr -d '\r')"
}

# Which process holds the app's UDP sockets: each one of the app's uid, and whether its inode is the main process's.
owner() {
  local pid u name
  u=$(uid)
  pid=$(adb shell pidof "$PKG" < /dev/null | tr -d '\r' | awk '{print $1}')
  name=$(adb shell cat "/proc/$pid/cmdline" < /dev/null | tr '\0' ' ')
  adb shell cat /proc/net/udp /proc/net/udp6 > "$OUT/udp.txt"
  adb exec-out run-as "$PKG" ls -l "/proc/$pid/fd" > "$OUT/fd.txt" 2>&1 || true
  python3 -I - "$u" "$pid" "$name" "$OUT/udp.txt" "$OUT/fd.txt" <<'PY'
import json, re, sys
uid, pid, name, udp, fd = sys.argv[1:]
mine = set(re.findall(r"socket:\[(\d+)\]", open(fd).read()))
rows = [l.split() for l in open(udp) if re.match(r"\s*\d+:", l)]
held = [{"local_port": int(r[1].split(":")[1], 16), "remote": r[2], "inode": r[9], "in_main_process": r[9] in mine} for r in rows if r[7] == uid]
others = sorted({r[7] for r in rows if r[7] != uid})
print(json.dumps({"uid": uid, "pid": pid, "process": name.strip(), "fds_read": bool(mine), "udp_of_uid": held, "udp_other_uids": others}))
PY
}

row() {
  printf '{"arm": "%s", "round": %s, "visit": "%s", "result": %s, "relay_log": %s}\n' "$ARM" "$1" "$2" "$3" \
    "$(file relay.log | tail -40 | python3 -I -c 'import json, sys; print(json.dumps(sys.stdin.read().splitlines()))')" >> "$OUT/rows.jsonl"
  echo "$ARM round $1 $2: $(head -c 240 <<<"$3")"
}

visit() {
  local round=$1 name=$2 result
  ARM=$3 PKG=${PKGS[$3]}
  for p in "${PKGS[@]}"; do adb shell am force-stop "$p"; done
  adb shell pm clear "$PKG" > /dev/null
  start "$name"
  case $name in
    fill | on-demand) result=$(wait_for "$name" 420) ;;
    return)
      local before open quic back
      before=$(wait_for return 240)
      open=$(doors)
      quic=$(owner)
      adb shell input keyevent KEYCODE_HOME
      sleep 60
      back=$(ask after)
      result=$(printf '{"before": %s, "doors": %s, "quic": %s, "after": %s}' "$before" "$open" "$quic" "$back") ;;
    change)
      adb shell am force-stop "$PKG"; adb shell svc wifi enable; default_is WIFI > /dev/null; start first
      local first off s20 on s40
      first=$(wait_for first 120)
      adb shell svc wifi disable; off=$(default_is CELLULAR); s20=$(ask 20)
      adb shell svc wifi enable; on=$(default_is WIFI); s40=$(ask 40)
      result=$(printf '{"first": %s, "off": %s, "slice20": %s, "on": %s, "slice40": %s}' "$first" "$off" "$s20" "$on" "$s40") ;;
  esac
  row "$round" "$name" "$result"
  adb shell am force-stop "$PKG"
  return 0
}

if [[ -n ${VISITS:-} ]]; then
  for arm in ${ARMS:-plain flutter}; do for v in $VISITS; do visit 1 "$v" "$arm"; done; done
  exit 0
fi
for round in $(seq "${ROUNDS:-2}"); do
  # Every arm and visit of the round in an order seeded before the run.
  for v in $(python3 -I -c "import random, sys; r = random.Random(20261227 + int(sys.argv[1]))
v = [f'{a}:{k}' for a in sys.argv[2].split() for k in ['fill', 'on-demand', 'return', 'change']]; print(*r.sample(v, len(v)))" "$round" "${ARMS:-plain flutter}"); do
    visit "$round" "${v#*:}" "${v%%:*}"
  done
done
