#!/usr/bin/env bash
# The visits of docs/app/evidence/shell-capacitor.md §Protocol on the booted emulator, the plain shell and the Capacitor
# app's two arms interleaved, rows appended to OUT/rows.jsonl.
#   lab/shells/capacitor/shell/android/run.sh SERIES.sbnd METADATA.json    in the plain shells' tree; adb and npx on
#   PATH; GRADLE= the plain shell's gradle command, CAP_JAVA= the JDK for Capacitor's; series-server built --release;
#   RELAY= libloopback_relay.so for x86_64; client/transport/ts/dist built; npm ci done in lab/shells/capacitor.
#   ROUNDS (2); ARMS (plain capacitor capacitor-loopback); VISITS= a list of visits run once for each arm in place of
#   the rounds (a mutant's run).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
APP="$(cd "$HERE/../.." && pwd)"
ROOT="$(cd "$APP/../../.." && pwd)"
PLAIN="$ROOT/lab/page-whole/android"
SBND=$1 METADATA=$2
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
SERVER_PORT=4433
PAGE_PORT=47200
BIN="${CARGO_TARGET_DIR:-$ROOT/target}/release"
ARMS=${ARMS:-plain capacitor capacitor-loopback}
declare -A PKGS=([plain]=net.wtpacs.pagewhole [capacitor]=net.wtpacs.shellcapacitor [capacitor-loopback]=net.wtpacs.shellcapacitor)
declare -A SERVE=([plain]= [capacitor]= [capacitor-loopback]="--es serve loopback")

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

build() {
  case $1 in
    plain)
      mkdir -p "$PLAIN/app/jniLibs/x86_64" && cp "$RELAY" "$PLAIN/app/jniLibs/x86_64/"
      (cd "$PLAIN" && SITE="$SITE" LAB="$OUT/lab" $GRADLE assembleDebug)
      adb install -r "$PLAIN/app/build/outputs/apk/debug/app-debug.apk" > /dev/null ;;
    capacitor)
      # The page's tree beside the template's start page, copied by Capacitor into assets/public.
      find "$APP/www" -mindepth 1 ! -name index.html -exec rm -rf {} +
      cp -R "$SITE"/. "$APP/www/"
      (cd "$APP" && { [[ -d android ]] || npx cap add android; } && npx cap copy android) > "$OUT/cap-build.log" 2>&1 \
        || { tail -60 "$OUT/cap-build.log"; exit 1; }
      local A="$APP/android/app" J="$APP/android/app/src/main/java/net/wtpacs"
      rm -f "$J/shellcapacitor/MainActivity.java"
      mkdir -p "$J/pagewhole" "$A/jniLibs/x86_64"
      cp "$HERE/MainActivity.kt" "$J/shellcapacitor/"
      cp "$PLAIN"/app/src/main/kotlin/net/wtpacs/pagewhole/*.kt "$J/pagewhole/"
      cp "$RELAY" "$A/jniLibs/x86_64/"
      grep -q androidx.webkit "$A/build.gradle" || cat "$HERE/shell.gradle" >> "$A/build.gradle"
      # The plain shell's manifest's two additions: the network's notice, and cleartext to the app's own loopback doors.
      grep -q ACCESS_NETWORK_STATE "$A/src/main/AndroidManifest.xml" || sed -i \
        -e 's|<application|<application android:usesCleartextTraffic="true"|' \
        -e 's|<uses-permission android:name="android.permission.INTERNET" />|&\n    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />|' \
        "$A/src/main/AndroidManifest.xml"
      (cd "$APP/android" && SITE="$SITE" LAB="$OUT/lab" JAVA_HOME="$CAP_JAVA" ./gradlew -q --init-script /tmp/mirror.gradle assembleDebug) \
        >> "$OUT/cap-build.log" 2>&1 || { tail -60 "$OUT/cap-build.log"; exit 1; }
      adb install -r "$A/build/outputs/apk/debug/app-debug.apk" > /dev/null ;;
  esac
}
# One Capacitor app serves both of its arms.
for app in $(tr ' ' '\n' <<<"$ARMS" | sed 's/-loopback$//' | sort -u); do build "$app"; done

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

start() { adb shell "am start -W -S -n $PKG/.MainActivity --es visit $1 ${SERVE[$ARM]}" > /dev/null; }
ask() { adb shell "am start -n $PKG/.MainActivity --es step $1" > /dev/null; wait_for "step-$1" 40; }

default_is() {
  python3 -I -c "import json, sys; sys.path.insert(0, sys.argv[1]); import emulator_networks as e
s, w = e.wait_for('adb', sys.argv[2], 30); print(json.dumps({'default': e.default_transport(s), 'waited_s': w}))" \
    "$ROOT/lab/session-survival" "$1"
}

uid() { adb shell "pm list packages -U $PKG" < /dev/null | tr -d '\r' | sed -n 's/.*uid://p'; }

# Another user (adb's shell, uid 2000) at every port the app listens on but the page's: the relay's answers 403 without
# the key.
doors() {
  local ports u
  u=$(uid)
  ports=$(adb shell cat /proc/net/tcp /proc/net/tcp6 | python3 -I -c 'import sys
print(*sorted({int(f[1].split(":")[1], 16) for f in (l.split() for l in sys.stdin) if len(f) > 7 and f[3] == "0A" and f[7] == sys.argv[1]}), sep="\n")' "$u")
  for p in $(grep -vx "$PAGE_PORT" <<<"$ports"); do
    adb shell "printf 'GET /?ask=fill:0-1 HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: Upgrade\r\nUpgrade: websocket\r\nSec-WebSocket-Version: 13\r\nSec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\n\r\n' | timeout 5 nc 127.0.0.1 $p | head -1" < /dev/null | tr -d '\r' | sed "s|^|$p |"
  done | python3 -I -c 'import json, sys; print(json.dumps({"listening_no_key": sys.stdin.read().splitlines(), "page_no_cookie": sys.argv[1] or "nothing listening"}))' \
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
  printf '{"arm": "%s", "round": %s, "visit": "%s", "result": %s, "origin": %s, "relay_log": %s}\n' "$ARM" "$1" "$2" "$3" "$(file origin.json | grep '^{' || echo null)" \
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
  for arm in $ARMS; do for v in $VISITS; do visit 1 "$v" "$arm"; done; done
  exit 0
fi
for round in $(seq "${ROUNDS:-2}"); do
  # Every arm and visit of the round in an order seeded before the run.
  for v in $(python3 -I -c "import random, sys; r = random.Random(20261228 + int(sys.argv[1]))
v = [f'{a}:{k}' for a in sys.argv[2].split() for k in ['fill', 'on-demand', 'return', 'change']]; print(*r.sample(v, len(v)))" "$round" "$ARMS"); do
    visit "$round" "${v#*:}" "${v%%:*}"
  done
done
