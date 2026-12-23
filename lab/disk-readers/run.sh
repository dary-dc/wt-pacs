#!/usr/bin/env bash
# The readers of asked frames, five arms and an A/A of each path, at 1 to 256 cold sessions, one fresh server a cell, the arms
# in order.py's order. Protocol and predictions: docs/disk-access/evidence/asked-frame-readers.md.
#   lab/disk-readers/run.sh --plan                 the budget, then exit
#   lab/disk-readers/run.sh [--quick] [--out DIR]  forced misses (--force-misses): the mechanism, not the device
#   lab/disk-readers/run.sh --past-ram SERIES.sbnd a series larger than RAM on the device under test; made if absent
#   lab/disk-readers/run.sh --fills --past-ram S   paced fills beside a warm asker, after those cells' frames; with
#                                                  MEM_MAX a second pass in a user cgroup: what-binds-first.md
# Env: ROUNDS (6), SESSIONS ("1 16 64 256"), ASKS a session (32; 16 past RAM; raised where a cell would hold under WAITS,
# 256), DEPTH (8), FRAME_BYTES (164000), STEP,
# SERVER_CPUS, CLIENT_CPUS (taskset lists; a quarter of the cores each by default), NICE (10).
# --fills: FILL_SESSIONS ("1 16 64 256"), FILL_MIB a session (8), LINK_MBIT (103), FILL_ROUNDS (3), WARM frames (64), MEM_MAX.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PLAN=0 QUICK=0 FILLS=0 PAST_RAM="" OUT=""
while (($#)); do
  case "$1" in
    --plan) PLAN=1 ;;
    --quick) QUICK=1 ;;
    --fills) FILLS=1 ;;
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
((FILLS == 0)) || [[ -n $PAST_RAM ]] || { echo "disk-readers: --fills needs --past-ram" >&2; exit 2; }
FILL_SESSIONS=${FILL_SESSIONS:-"1 16 64 256"} FILL_MIB=${FILL_MIB:-8} LINK_MBIT=${LINK_MBIT:-103}
FILL_ROUNDS=${FILL_ROUNDS:-3} WARM=${WARM:-64} MEM_MAX=${MEM_MAX:-}
FILL_FRAMES=$(( (FILL_MIB << 20) / FRAME_BYTES ))
GAP_US=$(( FRAME_BYTES * 8 / LINK_MBIT ))   # the client's pause after each frame: the link's rate, after quinn's buffers
# The send window: quinn's 10 MB today, 2 MB, and today's copy; F1 today's window with no frame read ahead.
PACED_ARMS=(F10 F10aa F2 F1)
declare -A PACED_FLAGS=([F10]="" [F10aa]="" [F2]="--send-window-bytes 2000000" [F1]="--fill-one-buffer")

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
  FILL_SPAN=$(( (FILL_FRAMES + GAP + FILL_FRAMES - 1) / FILL_FRAMES ))   # a paced fill's step: its frames and a window's gap
  SUM_FS=0 N_FS=0
  for s in $FILL_SESSIONS; do SUM_FS=$((SUM_FS + s)) N_FS=$((N_FS + 1)); done
  PASSES=$([[ -n $MEM_MAX ]] && echo 2 || echo 1)
  FILL_NEED=$(( PASSES * FILL_ROUNDS * ${#PACED_ARMS[@]} * (SUM_FS * FILL_FRAMES * FILL_SPAN + N_FS * (WARM + 2 * GAP)) ))
  ((FILLS == 0)) || NEED=$((NEED + FILL_NEED))
  RAM_FRAMES=$(( MEM_KIB * 1024 * 5 / 4 / FRAME_BYTES ))
  FRAMES=$(( NEED > RAM_FRAMES ? NEED : RAM_FRAMES ))
else
  STEP=${STEP:-1} FRAMES=2048
fi
SERIES_BYTES=$(( FRAMES * FRAME_BYTES ))
READ_BYTES=$(( ROUNDS * FRAME_BYTES * (SUM_ASKED * ${#ARMS[@]} + SUM_S * ASKS * ${#FILL_ARMS[@]}) ))
((FILLS == 0)) || READ_BYTES=$(( FRAME_BYTES * FILL_NEED / FILL_SPAN ))
EST_S=$(( ROUNDS * (${#ARMS[@]} + ${#FILL_ARMS[@]}) * N_S * 2 + READ_BYTES / (200 << 20) ))
{
  echo "disk-readers $( [[ -n $PAST_RAM ]] && echo "past RAM: $PAST_RAM" || echo "forced misses" ) · out $OUT"
  ((FILLS == 0)) || echo "fills: rounds $FILL_ROUNDS · sessions $FILL_SESSIONS · $FILL_FRAMES frames a session paced at $LINK_MBIT Mbit/s (gap $GAP_US µs) · arms ${PACED_ARMS[*]} · warm asker $WARM frames$( [[ -n $MEM_MAX ]] && echo " · a second pass under MemoryMax=$MEM_MAX")"
  echo "rounds $ROUNDS · sessions $SESSIONS · asks a session $(for s in $SESSIONS; do printf '%s ' "$(asks_at "$s")"; done)at depth $DEPTH$( [[ -n $PAST_RAM ]] && echo ", a fill's $ASKS") · frames of $FRAME_BYTES B, step $STEP"
  echo "series $FRAMES frames, $((SERIES_BYTES >> 20)) MiB$( [[ -n $PAST_RAM ]] && echo " (≥ 1.25 × RAM $((MEM_KIB >> 10)) MiB and the $NEED frames the rounds read once each)")"
  echo "disk: the series, ~3 GiB of build under target/, rows under $OUT · reads ~$((READ_BYTES >> 20)) MiB over the run"
  echo "time: ~$((EST_S / 60 + 6)) min (two release builds ~5 min the first time, then ~2 s a cell and the bytes at 200 MiB/s: a guess; timing.txt has the real one)"
  echo "server on cpus $SERVER_CPUS, client on $CLIENT_CPUS, both at nice $NICE; nothing runs as root"
  [[ -z $PAST_RAM ]] || echo "a machine in use: nice limits CPU only; the run fills the device's queue and evicts its page cache"
} >&2
((PLAN)) && exit 0
[[ -z $MEM_MAX ]] || systemd-run --user --scope --quiet -p "MemoryMax=$MEM_MAX" true \
  || { echo "disk-readers: MEM_MAX needs a user manager that can make a scope with MemoryMax" >&2; exit 1; }
mkdir -p "$OUT"
if [[ -n "$PAST_RAM" && ! -f "$PAST_RAM" ]]; then
  free_kib=$(df -Pk "$(dirname "$PAST_RAM")" | awk 'NR == 2 {print $4}')
  ((free_kib * 1024 > SERIES_BYTES * 11 / 10)) || { echo "disk-readers: $((SERIES_BYTES >> 30)) GiB will not fit beside $PAST_RAM" >&2; exit 1; }
  stage=$(dirname "$PAST_RAM")/.disk-readers-series name=$(basename "$PAST_RAM" .sbnd)
  OUT_ROOT=$stage NAME=$name BYTES=$FRAME_BYTES FRAMES=$FRAMES nice -n "$NICE" "$ROOT/lab/scripts/gen_live_cell_fixture.sh" >/dev/null
  mv "$stage/$name/$name.sbnd" "$PAST_RAM" && rm -r "$stage"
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

src=$(findmnt -no SOURCE -T "$SERIES")
dev=$(lsblk -no PKNAME "$src" 2>/dev/null | head -1 || true)
dev=${dev:-$(basename "$src")}   # a filesystem on the whole disk has no parent
{
  echo "host $(hostname) $(date -u +%FT%TZ) · commit $(git -C "$ROOT" rev-parse --short HEAD)"
  echo "kernel $(uname -r) · $(uname -m) · cpus $CORES · $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2-)"
  echo "mem $MEM_KIB kB · fs $(findmnt -no FSTYPE,SOURCE,OPTIONS -T "$SERIES")"
  echo "device $dev · scheduler $(cat "/sys/block/$dev/queue/scheduler" 2>/dev/null || echo ?) · nr_requests $(cat "/sys/block/$dev/queue/nr_requests" 2>/dev/null || echo ?) · rotational $(cat "/sys/block/$dev/queue/rotational" 2>/dev/null || echo ?)"
  echo "read_ahead_kb $(cat "/sys/class/bdi/$(mountpoint -d "$(findmnt -no TARGET -T "$SERIES")")/read_ahead_kb" 2>/dev/null || echo ?)"
  echo "lru_gen $(cat /sys/kernel/mm/lru_gen/enabled 2>/dev/null || echo absent) · max_sectors_kb $(cat "/sys/block/$dev/queue/max_sectors_kb" 2>/dev/null || echo ?) · $(grep MemAvailable /proc/meminfo | tr -s ' ')"
  echo "ulimit -l $(ulimit -l) -n $(ulimit -n) · io_uring_disabled $(cat /proc/sys/kernel/io_uring_disabled 2>/dev/null || echo absent) · load $(cut -d' ' -f1-3 /proc/loadavg)"
  echo "series $SERIES: $FRAMES frames, $(du -h "$SERIES" | cut -f1)"
} | tee "$OUT/host.txt" >&2

# The device's sectors read, reads and busy ms, then the page cache's refaults and activations: host-wide.
counters() {
  local d=(- - - - - - - - - -)
  [[ -r /sys/block/$dev/stat ]] && read -ra d <"/sys/block/$dev/stat"
  echo "${d[2]} ${d[0]} ${d[9]} $(awk '$1 == "workingset_refault_file" || $1 == "workingset_activate_file" {printf "%s ", $2}' /proc/vmstat)"
}
# after before → dev_bytes, dev_reads, dev_busy_ms, refaults, activations, tab-separated; - where the host has none.
delta() {
  local -a a=($1) b=($2) out=() i
  for i in 0 1 2 3 4; do [[ ${a[i]:--} == - || ${b[i]:--} == - ]] && out+=(-) || out+=($(( a[i] - b[i] ))); done
  [[ ${out[0]} == - ]] || out[0]=$(( out[0] * 512 ))
  (IFS=$'\t'; echo "${out[*]}")
}

port() { python3 -c 'import socket;s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.bind(("127.0.0.1",0));print(s.getsockname()[1])'; }
# One row: the client's columns, then hits, misses, sessions with a ring, peak threads, threads at the start.
cell() { # arm label sessions start server_ab-args...
  local arm=$1 label=$2 sessions=$3 start=$4 p log pid t_start row; shift 4
  p=$(port) log="$OUT/logs/$label-$arm-r$r.log"
  local force=--force-misses; [[ -n "$PAST_RAM" ]] && force=""
  # shellcheck disable=SC2086
  NO_COLOR=1 RUST_LOG=series_server=warn,series_server::transport::pipeline=info WTPACS_READ_PATH=${MODE[$arm]} \
    nice -n "$NICE" taskset -c "$SERVER_CPUS" "$SERVER" --port "$p" --series "$SERIES" --bind 127.0.0.1 \
    --cert-pem "$ROOT/server/dev-cert/cert.pem" --key-pem "$ROOT/server/dev-cert/key.pem" $force ${FLAGS[$arm]} >"$log" 2>&1 &
  pid=$!
  for _ in $(seq 1 200); do grep -q '^telemetry=' "$log" && break; sleep 0.05; done
  t_start=$(awk '/^Threads/ {print $2}' "/proc/$pid/status")
  local before; before=$(counters)
  (peak=0; while kill -0 "$pid" 2>/dev/null; do
     t=$(awk '/^Threads/ {print $2}' "/proc/$pid/status" 2>/dev/null || echo 0); ((t > peak)) && { peak=$t; echo "$peak" >"$log.threads"; }
     sleep 0.02; done) &
  local sampler=$!
  row=$(nice -n "$NICE" taskset -c "$CLIENT_CPUS" "$AB" --url "https://127.0.0.1:$p/" --server-pid "$pid" \
    --frames "$FRAMES" --sessions "$sessions" --start "$start" --step "$STEP" --disjoint \
    --label "$label" --variant "$arm" --temp "r$r" --no-header "$@" 2>"$log.client")
  for _ in $(seq 1 100); do (( $(grep -c 'session reads' "$log" || true) >= sessions )) && break; sleep 0.05; done
  local io; io=$(delta "$(counters)" "$before")
  kill "$sampler" 2>/dev/null; kill "$pid"; wait "$pid" 2>/dev/null || true
  local reads named
  reads=$(sed 's/\x1b\[[0-9;]*m//g' "$log" | grep 'session reads' \
    | awk '{for (i = 1; i <= NF; i++) { split($i, kv, "="); if (kv[1] == "hits") h += kv[2]
             if (kv[1] == "misses") m += kv[2]; if (kv[1] == "named" && kv[2] + 0 > n) n = kv[2] + 0
             if ($i == "ring=true") g++ } } END {printf "%d\t%d\t%d\t%d", h, m, g, n}')
  named=${reads##*$'\t'} reads=${reads%$'\t'*}
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$(awk -v n="$named" 'BEGIN {FS = OFS = "\t"} {$NF = n; print}' <<<"$row")" \
    "$reads" "$(cat "$log.threads" 2>/dev/null || echo "$t_start")" "$t_start" \
    "$(grep -o 'client_cpu_ns=[0-9]*' "$log.client" | tail -1 | cut -d= -f2)" "$SERVER_CORES" "$CLIENT_CORES" "$io"
}

# A field summed over the 'session reads' lines from line $2 on.
reads_sum() { sed 's/\x1b\[[0-9;]*m//g' "$1" | grep 'session reads' | tail -n +"$2" \
  | awk -v k="$3" '{for (i = 1; i <= NF; i++) { split($i, kv, "="); if (kv[1] == k) n += kv[2] } } END {print n + 0}'; }

# Paced fills from `start`, and one asked session re-reading WARM frames it read twice first, until the fills end.
paced_cell() { # arm sessions start pass
  local arm=$1 sessions=$2 start=$3 pass=$4 p log pid warm before io fill_row primed limit=()
  p=$(port) log="$OUT/logs/fills$sessions-$arm-$pass-r$r.log" warm=$((start + sessions * FILL_FRAMES * FILL_SPAN + GAP))
  [[ $pass == limited ]] && limit=(systemd-run --user --scope --quiet -p "MemoryMax=$MEM_MAX")
  # shellcheck disable=SC2086
  NO_COLOR=1 RUST_LOG=series_server=warn,series_server::transport::pipeline=info \
    "${limit[@]}" nice -n "$NICE" taskset -c "$SERVER_CPUS" "$SERVER" --port "$p" --series "$SERIES" --bind 127.0.0.1 \
    --cert-pem "$ROOT/server/dev-cert/cert.pem" --key-pem "$ROOT/server/dev-cert/key.pem" ${PACED_FLAGS[$arm]} >"$log" 2>&1 &
  pid=$!
  for _ in $(seq 1 200); do grep -q '^telemetry=' "$log" && break; sleep 0.05; done
  asker() { nice -n "$NICE" taskset -c "$CLIENT_CPUS" "$AB" --url "https://127.0.0.1:$p/" --frames "$FRAMES" \
    --mode on-demand --depth "$DEPTH" --asks "$WARM" --start "$warm" --label "warm$sessions" --variant "$arm" --temp "r$r" --no-header 2>/dev/null; }
  asker >/dev/null; asker >/dev/null
  for _ in $(seq 1 100); do (( $(grep -c 'session reads' "$log" || true) >= 2 )) && break; sleep 0.05; done
  primed=$(grep -c 'session reads' "$log")
  before=$(counters)
  nice -n "$NICE" taskset -c "$CLIENT_CPUS" "$AB" --url "https://127.0.0.1:$p/" --server-pid "$pid" --frames "$FRAMES" \
    --mode fill --sessions "$sessions" --asks "$FILL_FRAMES" --start "$start" --step "$FILL_SPAN" --disjoint --gap-us "$GAP_US" \
    --label "fills$sessions" --variant "$arm" --temp "r$r" --no-header >"$log.fill" 2>/dev/null &
  local fills=$!
  while kill -0 "$fills" 2>/dev/null; do asker >>"$log.warm" || true; done
  wait "$fills"
  for _ in $(seq 1 100); do (( $(grep -c 'session reads' "$log" || true) >= primed + sessions )) && break; sleep 0.05; done
  io=$(delta "$(counters)" "$before")
  kill "$pid"; wait "$pid" 2>/dev/null || true
  local n=$((primed + 1)) asked; asked=$(wc -l <"$log.warm")
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$(cut -f1-14 "$log.fill")" "$pass" \
    "$(reads_sum "$log" "$n" fill_hits)" "$(reads_sum "$log" "$n" fill_misses)" \
    "$(reads_sum "$log" "$n" tile_hits)" "$(reads_sum "$log" "$n" tile_misses)" "$asked" \
    "$(cut -f7 "$log.warm" | sort -n | awk '{v[NR] = $1} END {print NR ? v[int((NR + 1) / 2)] : "-"}')" \
    "$(cut -f9 "$log.warm" | sort -n | tail -1)" "$(( (sessions * FILL_FRAMES + asked * WARM) * FRAME_BYTES ))" "$io"
}

mkdir -p "$OUT/logs"
TSV="$OUT/rows.tsv"
IO_COLS='dev_bytes\tdev_reads\tdev_busy_ms\trefaults\tactivations'
printf "label\tarm\tround\tmode\tdepth\tasks\tp50_ns\tp90_ns\tp99_ns\twall_ns\tasks_per_s\tcpu_ns_per_ask\trss_kib\tmiss_pct\tnamed\thits\tmisses\trings\tthreads_peak\tthreads_start\tclient_cpu_ns\tserver_cores\tclient_cores\t$IO_COLS\n" >"$TSV"
next=0
take() { start=$next; next=$((next + $1)); }
t0=$(date +%s)
((FILLS)) && ROUNDS=0 && next=$((NEED - FILL_NEED))   # the pre-registered cells' frames stay theirs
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
if ((FILLS)); then
  FTSV="$OUT/fills.tsv"
  printf "label\tarm\tround\tmode\tdepth\tasks\tp50_ns\tp90_ns\tp99_ns\twall_ns\tasks_per_s\tcpu_ns_per_ask\trss_kib\tmiss_pct\tpass\tfill_hits\tfill_misses\twarm_hits\twarm_misses\twarm_asks\twarm_p50_ns\twarm_p99_ns\tserved_bytes\t$IO_COLS\n" >"$FTSV"
  for pass in open $([[ -n $MEM_MAX ]] && echo limited); do
    for r in $(seq 1 "$FILL_ROUNDS"); do
      for s in $FILL_SESSIONS; do
        for i in $(python3 "$ROOT/lab/scripts/order.py" row "${#PACED_ARMS[@]}" "$r"); do
          take $((s * FILL_FRAMES * FILL_SPAN + WARM + 2 * GAP))
          paced_cell "${PACED_ARMS[$i]}" "$s" "$start" "$pass" >>"$FTSV"
        done
      done
      echo "fills $pass round $r done $(date -u +%T)" >&2
    done
  done
  echo "cells $(( $(date +%s) - t0 )) s" >>"$OUT/timing.txt"
  python3 "$ROOT/lab/disk-readers/summary.py" "$FTSV" fills | tee "$OUT/summary.txt"
  exit 0
fi
echo "cells $(( $(date +%s) - t0 )) s" >>"$OUT/timing.txt"
python3 "$ROOT/lab/disk-readers/summary.py" "$TSV" "$([[ -n $PAST_RAM ]] && echo past-ram || echo forced)" | tee "$OUT/summary.txt"
