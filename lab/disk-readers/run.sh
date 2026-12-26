#!/usr/bin/env bash
# The readers of asked frames, five arms and an A/A of each path, at 1 to 256 cold sessions, one fresh server a cell, the arms
# in order.py's order. Protocol and predictions: docs/disk-access/evidence/asked-frame-readers.md.
#   lab/disk-readers/run.sh --plan                 the budget, then exit
#   lab/disk-readers/run.sh [--quick] [--out DIR]  forced misses (--force-misses): the mechanism, not the device
#   lab/disk-readers/run.sh --past-ram SERIES.sbnd a series larger than RAM on the device under test; made if absent
# Env: ROUNDS (6), SESSIONS ("1 16 64 256"), ASKS a session (32; 16 past RAM; raised where a cell would hold under WAITS,
# 256), DEPTH (8), FRAME_BYTES (164000), STEP,
# SERVER_CPUS, CLIENT_CPUS (taskset lists; a quarter of the cores each by default), NICE (10).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PLAN=0 QUICK=0 PAST_RAM="" OUT=""
while (($#)); do
  case "$1" in
    --plan) PLAN=1 ;;
    --quick) QUICK=1 ;;
    --past-ram) PAST_RAM=$(realpath -m "${2:?--past-ram SERIES}"); shift ;;
    --out) OUT=$(realpath -m "${2:?--out DIR}"); shift ;;
    *) echo "unknown argument $1" >&2; exit 2 ;;
  esac
  shift
done
ROUNDS=${ROUNDS:-$( ((QUICK)) && echo 1 || echo 6)}
SESSIONS=${SESSIONS:-$( ((QUICK)) && echo "1 16" || echo "1 16 64 256")}
ASKS=${ASKS:-$( ((QUICK)) && echo 8 || { [[ -n $PAST_RAM ]] && echo 16 || echo 32; })}
WAITS=${WAITS:-256}
DEPTH=${DEPTH:-8}
FRAME_BYTES=${FRAME_BYTES:-164000}
NICE=${NICE:-10}
OUT=${OUT:-$ROOT/.local/disk-readers/$(date -u +%Y%m%dT%H%MZ)}
CORES=$(nproc) QUARTER=$(( $(nproc) / 4 > 0 ? $(nproc) / 4 : 1 ))
SERVER_CPUS=${SERVER_CPUS:-0-$((QUARTER - 1))}
CLIENT_CPUS=${CLIENT_CPUS:-$((QUARTER % CORES))-$(( (2 * QUARTER - 1) % CORES ))}
SERVER_CORES=$(taskset -c "$SERVER_CPUS" nproc) CLIENT_CORES=$(taskset -c "$CLIENT_CPUS" nproc)
MEM_KIB=$(awk '/MemTotal/ {print $2}' /proc/meminfo)

# name, WTPACS_READ_PATH, lab flags past the regime's; A5 is today's reader, A1aa and A5aa the A/As of pool and ring.
ARMS=(A1 A1aa A2 A3 A4 A5 A5aa)
declare -A MODE=([A1]=pool [A1aa]=pool [A2]=pool [A3]=pool [A4]=auto [A5]=auto [A5aa]=auto)
declare -A FLAGS=([A1]="--ask-slots 1" [A1aa]="--ask-slots 1" [A2]="--ask-slots 1 --advise-tile-names"
                  [A3]="--ask-slots 4" [A4]="--ask-slots 1" [A5]="" [A5aa]="")
FILL_ARMS=(A5 A5aa)   # the arms differ only for asked frames; a fill is today's on every one

asks_at() { echo $(( (WAITS + $1 - 1) / $1 > ASKS ? (WAITS + $1 - 1) / $1 : ASKS )); }   # an on-demand session's asks
SUM_S=0 N_S=0 SUM_ASKED=0
for s in $SESSIONS; do SUM_S=$((SUM_S + s)) N_S=$((N_S + 1)) SUM_ASKED=$((SUM_ASKED + s * $(asks_at "$s"))); done
if [[ -n "$PAST_RAM" ]]; then
  RA_KB=$(cat "/sys/class/bdi/$(mountpoint -d "$(findmnt -no TARGET -T "$(dirname "$PAST_RAM")")")/read_ahead_kb" 2>/dev/null || echo 128)
  STEP=${STEP:-$(( RA_KB * 1024 / FRAME_BYTES + 2 ))}   # each ask past the kernel's own read-ahead of the last
  GAP=$(( (4 << 20) / FRAME_BYTES + 2 ))                 # past a fill's advised window, so no cell warms the next
  FILL_STEP=$(( (ASKS + GAP + ASKS - 1) / ASKS ))         # a fill session's start past the last one's window
  PER_ROUND=$(( ${#ARMS[@]} * (SUM_ASKED * STEP + N_S * GAP) + ${#FILL_ARMS[@]} * (SUM_S * ASKS * FILL_STEP + N_S * GAP) ))
  NEED=$(( ROUNDS * PER_ROUND ))
  RAM_FRAMES=$(( MEM_KIB * 1024 * 5 / 4 / FRAME_BYTES ))
  FRAMES=$(( NEED > RAM_FRAMES ? NEED : RAM_FRAMES ))
else
  STEP=${STEP:-1} FRAMES=2048
fi
SERIES_BYTES=$(( FRAMES * FRAME_BYTES ))
READ_BYTES=$(( ROUNDS * FRAME_BYTES * (SUM_ASKED * ${#ARMS[@]} + SUM_S * ASKS * ${#FILL_ARMS[@]}) ))
EST_S=$(( ROUNDS * (${#ARMS[@]} + ${#FILL_ARMS[@]}) * N_S * 2 + READ_BYTES / (200 << 20) ))
{
  echo "disk-readers $( [[ -n $PAST_RAM ]] && echo "past RAM: $PAST_RAM" || echo "forced misses" ) · out $OUT"
  echo "rounds $ROUNDS · sessions $SESSIONS · asks a session $(for s in $SESSIONS; do printf '%s ' "$(asks_at "$s")"; done)at depth $DEPTH$( [[ -n $PAST_RAM ]] && echo ", a fill's $ASKS") · frames of $FRAME_BYTES B, step $STEP"
  echo "series $FRAMES frames, $((SERIES_BYTES >> 20)) MiB$( [[ -n $PAST_RAM ]] && echo " (≥ 1.25 × RAM $((MEM_KIB >> 10)) MiB and the $NEED frames the rounds read once each)")"
  echo "disk: the series, ~3 GiB of build under target/, rows under $OUT · reads ~$((READ_BYTES >> 20)) MiB over the run"
  echo "time: ~$((EST_S / 60 + 6)) min (two release builds ~5 min the first time, then ~2 s a cell and the bytes at 200 MiB/s: a guess; timing.txt has the real one)"
  echo "server on cpus $SERVER_CPUS, client on $CLIENT_CPUS, both at nice $NICE; nothing runs as root"
  [[ -z $PAST_RAM ]] || echo "a machine in use: nice limits CPU only; the run fills the device's queue and evicts its page cache"
} >&2
((PLAN)) && exit 0
mkdir -p "$OUT"
if [[ -n "$PAST_RAM" && ! -f "$PAST_RAM" ]]; then
  free_kib=$(df -Pk "$(dirname "$PAST_RAM")" | awk 'NR == 2 {print $4}')
  ((free_kib * 1024 > SERIES_BYTES * 11 / 10)) || { echo "disk-readers: $((SERIES_BYTES >> 30)) GiB will not fit beside $PAST_RAM" >&2; exit 1; }
  OUT_ROOT=$(dirname "$(dirname "$PAST_RAM")") NAME=$(basename "$PAST_RAM" .sbnd) BYTES=$FRAME_BYTES FRAMES=$FRAMES \
    nice -n "$NICE" "$ROOT/lab/scripts/gen_live_cell_fixture.sh" >/dev/null
fi
SERIES=${PAST_RAM:-$OUT/series/asked_readers/asked_readers.sbnd}
[[ -f "$SERIES" ]] || OUT_ROOT="$OUT/series" NAME=asked_readers BYTES=$FRAME_BYTES FRAMES=$FRAMES \
  "$ROOT/lab/scripts/gen_live_cell_fixture.sh" >/dev/null
read -r FRAMES < <(python3 -c 'import struct,sys; print(struct.unpack("<I", open(sys.argv[1],"rb").read(16)[12:])[0])' "$SERIES")
if [[ -n "$PAST_RAM" ]]; then
  (( $(stat -c %s "$SERIES") * 4 >= MEM_KIB * 1024 * 5 )) || { echo "disk-readers: $SERIES is not 1.25 × RAM" >&2; exit 1; }
  ((FRAMES >= NEED)) || { echo "disk-readers: needs $NEED unread frames, $SERIES has $FRAMES" >&2; exit 1; }
fi

t0=$(date +%s)
cargo build -q --release -p series-server --features series-server/lab-levers --manifest-path "$ROOT/Cargo.toml"
(cd "$ROOT/lab" && cargo build -q --release -p disk-access-bench --bin server_ab)
SERVER="${CARGO_TARGET_DIR:-$ROOT/target}/release/series-server"
AB="$ROOT/lab/target/release/server_ab"
[[ -x "$AB" ]] || AB="${CARGO_TARGET_DIR:-$ROOT/target}/release/server_ab"
[[ -f "$ROOT/server/dev-cert/cert.pem" ]] || bash "$ROOT/server/scripts/gen_dev_cert.sh" >/dev/null
echo "build $(( $(date +%s) - t0 )) s" >"$OUT/timing.txt"

dev=$(lsblk -no PKNAME "$(findmnt -no SOURCE -T "$SERIES")" 2>/dev/null | head -1 || true)
{
  echo "host $(hostname) $(date -u +%FT%TZ) · commit $(git -C "$ROOT" rev-parse --short HEAD)"
  echo "kernel $(uname -r) · $(uname -m) · cpus $CORES · $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2-)"
  echo "mem $MEM_KIB kB · fs $(findmnt -no FSTYPE,SOURCE,OPTIONS -T "$SERIES")"
  echo "device $dev · scheduler $(cat "/sys/block/$dev/queue/scheduler" 2>/dev/null || echo ?) · nr_requests $(cat "/sys/block/$dev/queue/nr_requests" 2>/dev/null || echo ?) · rotational $(cat "/sys/block/$dev/queue/rotational" 2>/dev/null || echo ?)"
  echo "read_ahead_kb $(cat "/sys/class/bdi/$(mountpoint -d "$(findmnt -no TARGET -T "$SERIES")")/read_ahead_kb" 2>/dev/null || echo ?)"
  echo "ulimit -l $(ulimit -l) -n $(ulimit -n) · io_uring_disabled $(cat /proc/sys/kernel/io_uring_disabled 2>/dev/null || echo absent) · load $(cut -d' ' -f1-3 /proc/loadavg)"
  echo "series $SERIES: $FRAMES frames, $(du -h "$SERIES" | cut -f1)"
} | tee "$OUT/host.txt" >&2

trap 'kill $(jobs -p) 2>/dev/null || true' EXIT   # a failed cell leaves no server or sampler behind
port() { python3 -c 'import socket;s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.bind(("127.0.0.1",0));print(s.getsockname()[1])'; }
# One row: the client's columns, then hits, misses, sessions with a ring, peak threads, threads at the start.
cell() { # arm label sessions start server_ab-args...
  local arm=$1 label=$2 sessions=$3 start=$4 p log pid t_start row; shift 4
  p=$(port) log="$OUT/logs/$label-$arm-r$r.log"
  local force=--force-misses; [[ -n "$PAST_RAM" ]] && force=""
  # shellcheck disable=SC2086
  NO_COLOR=1 RUST_LOG=series_server=warn,series_server::transport::pipeline=info WTPACS_READ_PATH=${MODE[$arm]} \
    nice -n "$NICE" taskset -c "$SERVER_CPUS" "$SERVER" --port "$p" --series "$SERIES" --bind 127.0.0.1 \
    --cert-pem "$ROOT/server/dev-cert/cert.pem" --key-pem "$ROOT/server/dev-cert/key.pem" $force ${FLAGS[$arm]} \
    --max-sessions $((2 * sessions)) --max-sessions-per-address $((2 * sessions)) >"$log" 2>&1 &
  pid=$!
  for _ in $(seq 1 200); do grep -q '^telemetry=' "$log" && break; sleep 0.05; done
  t_start=$(awk '/^Threads/ {print $2}' "/proc/$pid/status")
  (peak=0; while kill -0 "$pid" 2>/dev/null; do
     t=$(awk '/^Threads/ {print $2}' "/proc/$pid/status" 2>/dev/null || echo 0); ((t > peak)) && { peak=$t; echo "$peak" >"$log.threads"; }
     sleep 0.02; done) &
  local sampler=$!
  row=$(nice -n "$NICE" taskset -c "$CLIENT_CPUS" "$AB" --url "https://127.0.0.1:$p/" --server-pid "$pid" \
    --frames "$FRAMES" --sessions "$sessions" --start "$start" --step "$STEP" --disjoint \
    --label "$label" --variant "$arm" --temp "r$r" --no-header "$@" 2>"$log.client")
  for _ in $(seq 1 100); do (( $(grep -c 'session reads' "$log" || true) >= sessions )) && break; sleep 0.05; done
  kill "$sampler" 2>/dev/null; kill "$pid"; wait "$pid" 2>/dev/null || true
  local reads named
  reads=$(sed 's/\x1b\[[0-9;]*m//g' "$log" | grep 'session reads' \
    | awk '{for (i = 1; i <= NF; i++) { split($i, kv, "="); if (kv[1] == "hits") h += kv[2]
             if (kv[1] == "misses") m += kv[2]; if (kv[1] == "named" && kv[2] + 0 > n) n = kv[2] + 0
             if ($i == "ring=true") g++ } } END {printf "%d\t%d\t%d\t%d", h, m, g, n}')
  named=${reads##*$'\t'} reads=${reads%$'\t'*}
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$(awk -v n="$named" 'BEGIN {FS = OFS = "\t"} {$NF = n; print}' <<<"$row")" \
    "$reads" "$(cat "$log.threads" 2>/dev/null || echo "$t_start")" "$t_start" \
    "$(grep -o 'client_cpu_ns=[0-9]*' "$log.client" | tail -1 | cut -d= -f2)" "$SERVER_CORES" "$CLIENT_CORES"
}

mkdir -p "$OUT/logs"
TSV="$OUT/rows.tsv"
printf 'label\tarm\tround\tmode\tdepth\tasks\tp50_ns\tp90_ns\tp99_ns\twall_ns\tasks_per_s\tcpu_ns_per_ask\trss_kib\tmiss_pct\tnamed\thits\tmisses\trings\tthreads_peak\tthreads_start\tclient_cpu_ns\tserver_cores\tclient_cores\n' >"$TSV"
next=0
take() { start=$next; next=$((next + $1)); }
t0=$(date +%s)
for r in $(seq 1 "$ROUNDS"); do
  for s in $SESSIONS; do
    for i in $(python3 "$ROOT/lab/scripts/order.py" row "${#ARMS[@]}" "$r"); do
      arm=${ARMS[$i]}
      [[ -n "$PAST_RAM" ]] && take $((s * $(asks_at "$s") * STEP + GAP)) || start=0
      cell "$arm" "s$s" "$s" "$start" --mode on-demand --depth "$DEPTH" --asks "$(asks_at "$s")" >>"$TSV"

    done
    if [[ -n "$PAST_RAM" ]]; then
      for i in $(python3 "$ROOT/lab/scripts/order.py" row "${#FILL_ARMS[@]}" "$r"); do
        take $((s * ASKS * FILL_STEP + GAP))
        STEP=$FILL_STEP cell "${FILL_ARMS[$i]}" "fill$s" "$s" "$start" --mode fill --asks "$ASKS" >>"$TSV"
      done
    fi
  done
  echo "round $r done $(date -u +%T)" >&2
done
echo "cells $(( $(date +%s) - t0 )) s" >>"$OUT/timing.txt"
python3 "$ROOT/lab/disk-readers/summary.py" "$TSV" "$([[ -n $PAST_RAM ]] && echo past-ram || echo forced)" | tee "$OUT/summary.txt"
