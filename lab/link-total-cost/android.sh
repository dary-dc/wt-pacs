#!/usr/bin/env bash
# The arms of docs/app/evidence/link-total-cost.md on the device adb reaches, ROUNDS rounds in a seeded order, decode
# off then on, each visit's samples and result in OUT/<round>-<arm>-d<decode>/; the series' server and the relay run on
# the device itself.
#   lab/link-total-cost/android.sh KIT ABI   adb on PATH; KIT: kit.sh's, ABI: x86_64 or aarch64, the device's;
#   ROUNDS= (5); BYTES= a visit's (1 GiB); ARMS=; CONGESTION= the server's controller (bbr); CONGESTION_ROUNDS= (0):
#   then `port` with the server's controller each of CONGESTION_ARMS (`bbr bbr-bound`), interleaved, into
#   OUT/congestion/ (docs/native/evidence/asked-frame-steps.md); BUDGET_S= (none): no visit starts that the longest so far
#   would carry past it.
# Run again with the same OUT, it keeps the visits done and does the rest: docs/app/evidence/link-total-cost.md §The S23 sitting.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
KIT="$(realpath "$1")" ABI=$2
SBND=$(ls "$KIT"/series/*.sbnd) BINS="$KIT/bin/$ABI" C="$KIT/cert"
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS=${ROUNDS:-5} BYTES=${BYTES:-1073741824} ARMS=${ARMS:-wt ws port shared journal} CONGESTION=${CONGESTION:-bbr} CONGESTION_ROUNDS=${CONGESTION_ROUNDS:-0}
BUDGET_S=${BUDGET_S:-} START=$SECONDS LONGEST=0 RUN=$(date +%s)
(cd "$KIT" && sha256sum -c --quiet SHA256SUMS)
openssl x509 -in "$C/cert.pem" -noout -checkend 0 >/dev/null || { echo "the kit's certificate has expired: a new kit" >&2; exit 2; }
CONGESTION_ARMS=${CONGESTION_ARMS:-bbr bbr-bound}
PKG=net.wtpacs.viewershell DIR=/data/local/tmp/link-total-cost RELAY=ws://127.0.0.1:47100/ DEADLINE=900 SEED=20261225

WEBVIEW=$(adb shell dumpsys webviewupdate | grep -m1 -i 'current webview package' | grep -oE '\([a-z][a-z0-9_]*(\.[a-z0-9_]+)+' | head -1 | tr -d '(')
{
  echo "webview=$WEBVIEW"
  echo "clk_tck=$(adb shell getconf CLK_TCK | tr -d '\r')"
  for p in ro.product.model ro.build.fingerprint ro.build.version.sdk; do echo "$p=$(adb shell getprop $p | tr -d '\r')"; done
  adb shell cat /proc/meminfo | head -1
  adb shell dumpsys package "$WEBVIEW" | grep -m1 versionName
  for k in rmem_default rmem_max; do echo "net.core.$k=$(adb shell cat /proc/sys/net/core/$k | tr -d '\r')"; done
  echo "battery=$(adb shell dumpsys battery | grep -E '^ *(AC|USB|Wireless) powered: true' | tr -d '\r' | paste -sd' ')"
  echo "wifi_on=$(adb shell settings get global wifi_on | tr -d '\r')"
  for k in mobile_data mobile_data1 mobile_data2; do echo "$k=$(adb shell settings get global $k | tr -d '\r')"; done
} | tee "$OUT/device-arms.txt"
# The frames are served on the device itself: a dial off it would be a fault, and mobile data would carry it.
if grep -qE '^mobile_data[0-9]*=1$' "$OUT/device-arms.txt"; then
  echo "mobile data is on: turn it off (Settings, Connections, Data usage) and run the same command again" >&2
  exit 2
fi

hash="$(openssl x509 -in "$C/cert.pem" -outform DER | openssl dgst -sha256 | awk '{print $NF}')"
adb install -r "$KIT/shell.apk" >/dev/null

# By name: `pkill -f` on the folder would match its own shell's command line.
STOP="pkill -x series-server; pkill -x loopback-relay; true"
HELD=()
ended() {
  local status=$?
  kill "${HELD[@]}" 2>/dev/null || true
  adb shell "$STOP; svc power stayon false" 2>/dev/null || true
  if ((status)); then echo "stopped ($status): the same command again keeps the visits done and does the rest" >&2; fi
}
trap ended EXIT
adb shell "$STOP; rm -rf $DIR && mkdir -p $DIR && touch $DIR/live-$RUN"
adb push "$BINS/series-server" "$BINS/loopback-relay" "$SBND" \
  "$C/cert.pem" "$C/key.pem" "$DIR/" >/dev/null
adb shell "chmod 755 $DIR/series-server $DIR/loopback-relay"
# Waits up to 60 s for the device's file $1 to hold the line starting $2, else shows $3 and fails.
started() {
  for _ in $(seq 60); do adb shell cat "$1" 2>/dev/null | grep -q "^$2" && return; sleep 1; done
  adb shell cat "$3" | tail -5
  return 1
}
# The series' server with congestion controller $1, its path samples to the device's $2: every connection's QUIC
# counters each 50 ms, quinn's floor here (docs/native/evidence/asked-frame-steps.md). Each held by an `adb shell` of
# its own on this host: a process left in the background holds the shell open anyway.
serve() {
  adb shell "cd $DIR && rm -f server.out && WTPACS_PATH_TELEMETRY=1 WTPACS_PATH_TELEMETRY_MS=50 WTPACS_PATH_TELEMETRY_PATH=$2 \
    exec $DIR/series-server --port 4433 --series $(basename "$SBND") --raw-quic --cert-pem cert.pem --key-pem key.pem \
    --congestion $1 --allow-origin http://127.0.0.1:47200 >server.out 2>>server.log" </dev/null &
  SERVER=$!
  started "$DIR/server.out" cert_sha256= "$DIR/server.log"
}
serve "$CONGESTION" "$DIR/path.jsonl"
HELD=("$SERVER")
adb shell "cd $DIR && exec $DIR/loopback-relay --server https://127.0.0.1:4433/ --cert-sha256 $hash --listen 127.0.0.1:47100 \
  --key $(cat "$C/relay-key") >relay.out 2>relay.log" </dev/null &
HELD+=($!)
started "$DIR/relay.out" ws_url= "$DIR/relay.log"
adb shell svc power stayon true

here() { [[ $(adb get-state 2>/dev/null) == device ]]; }
gone() { echo "the device is gone" >&2; exit 75; }

# Waits up to $1 s for the app's files/cost.json and prints it, else its last progress as a timeout; fails when the
# device is gone.
cost() {
  local got
  for _ in $(seq "$1"); do
    here || return 1
    got=$(adb exec-out run-as "$PKG" cat files/cost.json 2>/dev/null || true)
    if [[ $got == '{'* ]]; then echo "$got"; return; fi
    sleep 1
  done
  got=$(adb exec-out run-as "$PKG" cat files/progress.json 2>/dev/null || true)
  echo "{\"timeout\": ${got:-null}}"
}

# The kernel's UDP datagrams dropped on a full receive buffer, every socket on the device.
drops() {
  local n
  n=$(adb shell cat /proc/net/snmp | tr -d '\r' | awk '$1 == "Udp:" { if (!c) { for (i = 2; i <= NF; i++) if ($i == "RcvbufErrors") c = i } else { print $c; exit } }' || true)
  echo "${n:-null}"
}

# Each UDP socket's drops on the device whenever they change, every 50 ms: `<inode> <local> <remote> <uid> <drops>`
# (/proc/net/udp's columns, hex addresses), then `t <epoch ns>` stamped after the read, until asked to stop or a later
# run of this script has begun.
socket_drops() {
  adb shell "while [ -e $DIR/live-$RUN ] && [ ! -e $DIR/stop-drops ]; do cat /proc/net/udp /proc/net/udp6; echo t \$(date +%s%N); sleep 0.05; done" |
    awk '$1 == "t" { print; next } $1 ~ /:$/ && (!($10 in last) || last[$10] != $NF) { last[$10] = $NF; print $10, $2, $3, $8, $NF }'
}

battery() { adb shell dumpsys battery | grep -E '^ *(level|temperature):' | tr -d '\r ' | paste -sd' '; }

visit() {
  local round=$1 arm=$2 decode=$3 dir=${4:-"$OUT/$1-$2-d$3"} link t0 got
  if [[ -e $dir/visit.json ]]; then echo "round $round $arm decode $decode: done before"; return; fi
  if [[ -n $BUDGET_S ]] && (( SECONDS - START + LONGEST > BUDGET_S )); then
    echo "round $round $arm decode $decode: not started, the budget's ${BUDGET_S} s would be passed; the same command again does it"
    return
  fi
  rm -rf "$dir" && mkdir -p "$dir"
  link=$([[ $arm == shared || $arm == journal ]] && echo "$arm" || echo messages)
  adb shell am force-stop "$PKG"
  adb shell pm clear "$PKG" >/dev/null
  # One sample before the launch: the relay's ticks so far are not this visit's (read.py `spent`).
  touch "$dir/stop" && python3 -I "$HERE/sample_android.py" "$dir/before.jsonl" "$dir/stop" "$PKG" "$WEBVIEW" -- loopback-relay series-server
  rm -f "$dir/stop"
  python3 -I "$HERE/sample_android.py" "$dir/samples.jsonl" "$dir/stop" "$PKG" "$WEBVIEW" -- loopback-relay series-server &
  local sampler=$! before_battery before_drops dropper
  adb shell rm -f "$DIR/stop-drops"
  socket_drops >"$dir/socket-drops.txt" &
  dropper=$!
  HELD+=("$sampler" "$dropper")
  before_battery=$(battery) before_drops=$(drops)
  t0=$(date +%s.%N)
  adb shell "am start -W -n $PKG/.MainActivity --es page '/lab/link-total-cost/index.html?arm=$arm&decode=$decode&bytes=$BYTES' \
    --es visit cost --es link $link --es relay $RELAY" >/dev/null
  got=$(cost "$DEADLINE") || gone
  local s
  s=$(python3 -I -c 'import sys; print(round(float(sys.argv[2]) - float(sys.argv[1]), 1))' "$t0" "$(date +%s.%N)")
  touch "$dir/stop" && wait "$sampler" || true
  adb shell touch "$DIR/stop-drops" && wait "$dropper" || true
  adb shell am force-stop "$PKG"
  here || gone
  LONGEST=$(python3 -I -c 'import sys; print(max(int(sys.argv[1]), int(float(sys.argv[2])) + 1))' "$LONGEST" "$s")
  printf '{"order": "%s", "congestion": "%s", "visit_s": %s, "battery": ["%s", "%s"], "udp_rcvbuf_errors": [%s, %s], "result": %s}\n' \
    "$ORDER" "$CONGESTION" "$s" "$before_battery" "$(battery)" "$before_drops" "$(drops)" "$got" >"$dir/visit.part" && mv "$dir/visit.part" "$dir/visit.json"
  echo "round $round $arm decode $decode: $(head -c 260 "$dir/visit.json")"
}

# The arms $3.. in the seeded order of round $1, decode $2.
order() {
  python3 -I -c "import random, sys; a = sys.argv[3:]; random.Random(int(sys.argv[1]) + 10 * int(sys.argv[2])).shuffle(a); print(' '.join(a))" "$@"
}
# Not counted: a sitting's first visit finds the sampler slow and its window opening before the app is seen (a miss
# by name, read.py); a short one takes that.
rm -rf "$OUT/warmup"
ORDER=warmup BYTES=$((1 << 28)) visit 0 wt 0 "$OUT/warmup/0-wt-d0"
for round in $(seq "$ROUNDS"); do
  for decode in 0 1; do
    # shellcheck disable=SC2086
    ORDER=$(order "$((SEED + round))" "$decode" $ARMS)
    for arm in $ORDER; do visit "$round" "$arm" "$decode"; done
  done
done
for round in $(seq "$CONGESTION_ROUNDS"); do
  for decode in 0 1; do
    # shellcheck disable=SC2086
    ORDER=$(order "$((SEED + 100 + round))" "$decode" $CONGESTION_ARMS)
    for cc in $ORDER; do
      dir="$OUT/congestion/$round-port-$cc-d$decode"
      adb shell pkill -x series-server; wait "${HELD[0]}" 2>/dev/null || true
      serve "$cc" "$DIR/path-ab.jsonl"
      HELD[0]=$SERVER
      CONGESTION=$cc visit "$round" port "$decode" "$dir"
      adb exec-out "cat $DIR/path-ab.jsonl; rm $DIR/path-ab.jsonl" | gzip >"$dir/path.jsonl.gz"
      adb shell cat "$DIR/server.out" >"$dir/server.out" || true
    done
  done
done
adb shell cat "$DIR/server.log" | tail -20 >"$OUT/server.log" || true
adb shell cat "$DIR/relay.log" | tail -20 >"$OUT/relay.log" || true
adb exec-out cat "$DIR/path.jsonl" | gzip >"$OUT/path.jsonl.gz" || true
python3 -I "$HERE/read.py" "$OUT" "$SBND" >"$OUT/rows.jsonl" 2>"$OUT/verdict.json" || true
python3 -I "$HERE/wakes.py" "$OUT" "$SBND" >"$OUT/wakes.jsonl" 2>"$OUT/wakes-verdict.json" || true
python3 -I "$HERE/table.py" "$OUT" "$SBND"
