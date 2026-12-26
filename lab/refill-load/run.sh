#!/usr/bin/env bash
# The run of docs/transport/evidence/refill-when-busy.md §4, on one Linux runner with sudo: one shaped link per session
# (an HTB class by the client's port, a netem leaf with the cell's rate, delay and queue), today's send window
# against the small bound, every read through the pool, interleaved.
#   lab/refill-load/run.sh OUT ROUNDS
set -euo pipefail
OUT=$1 ROUNDS=$2
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
BIN="${CARGO_TARGET_DIR:-$ROOT/target}/release"
BASE_PORT=20000
# cell: name, Mbit/s a session, RTT ms, netem queue in packets, the fill asked, the session counts
CELLS=(
  "lan 1000 1 400 0-49 1,2"
  "nearby 200 2 400 0-49 1,2,4,8,16"
  "common 20 40 200 0-9 1,8,32,64,128"
)
ARMS=(today bound)
mkdir -p "$OUT/series" "$OUT/visits"

FRAMES=50 node "$ROOT/lab/want-message/series.mjs" "$OUT/series" >/dev/null
"$BIN/pack-series" --metadata "$OUT/series/metadata.json" --frames "$OUT/series/frames" --output "$OUT/series/series.sbnd" >/dev/null
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$OUT/key.pem" -out "$OUT/cert.pem" -days 2 -nodes \
  -subj '/CN=localhost' -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1' 2>/dev/null
HASH="$(openssl x509 -in "$OUT/cert.pem" -outform DER | openssl dgst -sha256 | awk '{print $NF}')"

links() {  # RATE RTT QUEUE SESSIONS: one class per client port, the rest of loopback unshaped
  sudo tc qdisc del dev lo root 2>/dev/null || true
  sudo tc qdisc add dev lo root handle 1: htb default 9999
  sudo tc class add dev lo parent 1: classid 1:9999 htb rate 100gbit
  for ((i = 0; i < $4; i++)); do
    local id=$((i + 10))
    sudo tc class add dev lo parent 1: classid "1:$id" htb rate 100gbit
    sudo tc qdisc add dev lo parent "1:$id" handle "$id:" netem delay "${2}ms" rate "${1}mbit" limit "$3"
    sudo tc filter add dev lo parent 1: protocol ip prio 1 u32 match ip protocol 17 0xff match ip dport $((BASE_PORT + i)) 0xffff flowid "1:$id"
  done
}

cpu_ticks() { awk '{print $14 + $15}' "/proc/$1/stat"; }

visit() {  # CELL RATE RTT FILL SESSIONS ARM ROUND
  local name="$1-$5-$6-r$7" flags=(--force-pool-reads --segmentation-offload false --max-sessions-per-address 256) pid t0 c0 c1 t1
  [[ $6 == bound ]] && flags+=(--begin-under-cwnd)
  RUST_LOG=series_server=info,series_server::transport::link=debug taskset -c 0,1 "$BIN/series-server" --port 4433 \
    --series "$OUT/series/series.sbnd" --raw-quic --cert-pem "$OUT/cert.pem" --key-pem "$OUT/key.pem" "${flags[@]}" \
    >"$OUT/visits/$name.out" 2>"$OUT/visits/$name.log" &
  pid=$!
  until grep -q '^cert_sha256=' "$OUT/visits/$name.out"; do kill -0 "$pid"; sleep 0.2; done
  t0=$(date +%s%N) c0=$(cpu_ticks "$pid")
  taskset -c 2,3 "$BIN/refill-load" --cert-sha256 "$HASH" --sessions "$5" --base-port "$BASE_PORT" --frames "$4" \
    >"$OUT/visits/$name.jsonl"
  c1=$(cpu_ticks "$pid") t1=$(date +%s%N)
  kill "$pid"; wait "$pid" 2>/dev/null || true
  python3 - "$OUT/visits/$name.out" "$1" "$2" "$3" "$4" "$5" "$6" "$7" "$((c1 - c0))" "$((t1 - t0))" "$(getconf CLK_TCK)" \
    "$OUT/visits/$name.jsonl" >>"$OUT/rows.jsonl" <<'PY'
import json, re, sys
log, cell, rate, rtt, fill, n, arm, rnd, ticks, ns, hz, rows = sys.argv[1:]
# Each frame handed to quinn, with the connection's unsent bytes then; a fill's first frame is begun at 0 by construction.
text = re.sub(r"\x1b\[[0-9;]*m", "", open(log).read())
first = int(fill.split("-")[0])
begun = [int(u) for f, u in re.findall(r"frame begun frame=(\d+) unsent=(\d+)", text) if int(f) != first]
sessions = [json.loads(l) for l in open(rows) if l.strip()]
print(json.dumps({"cell": cell, "rate_mbit": float(rate), "rtt_ms": float(rtt), "fill": fill, "sessions": int(n), "arm": arm,
                  "round": int(rnd), "server_cpu_s": int(ticks) / int(hz), "wall_s": int(ns) / 1e9, "begun": len(begun),
                  "begun_unsent_0": sum(u == 0 for u in begun), "session_rows": sessions}))
PY
}

for ((round = 0; round < ROUNDS; round++)); do
  units=()
  for cell in "${CELLS[@]}"; do
    read -r cname rate rtt queue fill counts <<<"$cell"
    for n in ${counts//,/ }; do units+=("$cname $rate $rtt $queue $fill $n"); done
  done
  for u in $(python3 "$ROOT/lab/scripts/order.py" row "${#units[@]}" "$round"); do
    read -r cname rate rtt queue fill n <<<"${units[$u]}"
    links "$rate" "$rtt" "$queue" "$n"
    for a in $(python3 "$ROOT/lab/scripts/order.py" row 2 $((round + u))); do
      visit "$cname" "$rate" "$rtt" "$fill" "$n" "${ARMS[$a]}" "$round"
      echo "round $round $cname n=$n ${ARMS[$a]} done"
    done
  done
done
sudo tc qdisc del dev lo root 2>/dev/null || true
