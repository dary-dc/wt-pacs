#!/usr/bin/env bash
# Every case RUNS times (5), all side by side, each run in its own two network namespaces: README.md.
#   run.sh [CASE...]    the first table's cases: moves stays reconnects silent-keep-alive silent
#                       the second's: gap-short gap-long gap-reader route-moves same-address tcp moves-ipv6
#                       receives-10 receives-50 receives-100 receives-full
#                       the third's: lost-writes lost-padded lost-keep-alive lost-owed-ack writes-slowly
# Root and iproute2; without root it runs itself again inside a user namespace.
set -euo pipefail
if [[ $(id -u) != 0 ]]; then
  exec unshare --user --map-root-user --net --mount --pid --fork --mount-proc "$0" "$@"
fi
# ip netns keeps its names under /run/netns, which a user namespace cannot write.
if [[ ! -w /run ]]; then
  mount -t tmpfs tmpfs /run
fi
HERE="$(cd "$(dirname "$0")" && pwd)"
BIN="${BIN:-$HERE/../../target/debug/migration}"
RUNS="${RUNS:-5}"
[[ $# -gt 0 ]] || set -- moves stays reconnects silent-keep-alive silent
CASES=("$@")
OUT="$(mktemp -d)"

within_10s() {
  for ((i = 0; i < 200; i++)); do "$@" && return; sleep 0.05; done
  return 1
}

# A receiver's cuts fall at RUNS x ROUNDS moments spread evenly over its server's spacing; ROUND (0 ..) is this call's.
cut_offset() {
  # Half a second from the slow writer's ticks, so its first write after the cut falls inside the hold.
  [[ $1 != lost-* && $1 != writes-slowly ]] || { echo 2.5; return; }
  local spacing=${1#receives-}
  [[ $spacing =~ ^[0-9]+$ ]] || spacing=0
  awk -v ms="$spacing" -v k="$2" -v n="$RUNS" -v r="${ROUND:-0}" -v rs="${ROUNDS:-1}" \
    'BEGIN { print 2 + ms * ((k - 1) * rs + r) / (n * rs) / 1000 }'
}

cut() {
  local case=$1 client=$2
  case $case in
    route-moves) ip -n "$client" route del default via 10.1.0.1 ;;
    gap-*) ip -n "$client" link set lte down && ip -n "$client" link del wifi ;;
    same-address) ip -n "$client" link set lte down && ip -n "$client" link set wifi down ;;
    tcp) ip -n "$3" -s link show lte >"$4/lte-before"; ip -n "$client" link del wifi ;;
    lost-* | writes-slowly) hold "$case" "$3" && ip -n "$client" link del wifi ;;
    *) ip -n "$client" link del wifi ;;
  esac
}

# What the server sends over lte is dropped (counted only, for writes-slowly) and what it receives counted, until release.
hold() {
  local verdict=drop
  [[ $1 != writes-slowly ]] || verdict=accept
  ip netns exec "$2" nft -f - <<EOF
table inet hold {
  chain out { type filter hook output priority 0; oifname "lte" counter $verdict; }
  chain in { type filter hook input priority 0; iifname "lte" counter; }
}
EOF
}

# The hold's counters 2 s after the cut, then the hold lifted.
release() {
  sleep 2
  ip netns exec "$1" nft list table inet hold >"$2/held"
  ip netns exec "$1" nft delete table inet hold
}

# The link back after a gap: 1 s; 2 s for gap-reader (past its 1.5 s keep-alive); 4 s for gap-long (past the 3 s idle limit).
restore() {
  local case=$1 client=$2 dir=$3
  case $case in
    gap-*)
      sleep "$(case $case in gap-long) echo 4 ;; gap-reader) echo 2 ;; *) echo 1 ;; esac)"
      ip -n "$client" link set lte up
      ip -n "$client" route add default via 10.2.0.1 metric 2 ;;
    same-address)
      sleep 1
      ip -n "$client" link set wifi up
      ip -n "$client" route add default via 10.1.0.1 metric 1 ;;
    lost-* | writes-slowly) release "$4" "$dir"; return ;;
    *) return ;;
  esac
  date +%s.%N >"$dir/restored"
}

# What the TCP client sent after the cut, as the server's lte link counted it, and its socket's retransmission state.
tcp_counts() {
  local client=$1 server=$2 dir=$3
  sleep 7
  ip -n "$server" -s link show lte >"$dir/lte-after"
  ip netns exec "$client" ss -tin state established >"$dir/ss"
  ip netns exec "$client" nstat -az TcpActiveOpens TcpRetransSegs IpOutNoRoutes >"$dir/nstat-client"
  ip netns exec "$server" nstat -az TcpPassiveOpens TcpInSegs >"$dir/nstat-server"
}

one_run() {
  local case=$1 client=mig-$1-$2-c server=mig-$1-$2-s dir=$OUT/$1-$2
  mkdir -p "$dir"
  ip netns add "$client"
  ip netns add "$server"
  ip link add wifi netns "$client" type veth peer name wifi netns "$server"
  ip link add lte netns "$client" type veth peer name lte netns "$server"
  ip -n "$server" addr add 10.9.0.1/32 dev lo
  ip -n "$server" addr add 10.1.0.1/24 dev wifi
  ip -n "$server" addr add 10.2.0.1/24 dev lte
  ip -n "$client" addr add 10.1.0.2/24 dev wifi
  ip -n "$client" addr add 10.2.0.2/24 dev lte
  for ns in "$client" "$server"; do
    for dev in lo wifi lte; do ip -n "$ns" link set "$dev" up; done
  done
  ip -n "$client" route add default via 10.1.0.1 metric 1
  ip -n "$client" route add default via 10.2.0.1 metric 2
  if [[ $case == moves-ipv6 ]]; then
    ip -n "$server" addr add fd00:9::1/128 dev lo
    ip -n "$server" addr add fd00:1::1/64 dev wifi nodad
    ip -n "$server" addr add fd00:2::1/64 dev lte nodad
    ip -n "$client" addr add fd00:1::2/64 dev wifi nodad
    ip -n "$client" addr add fd00:2::2/64 dev lte nodad
    ip -n "$client" -6 route add default via fd00:1::1 metric 1
    ip -n "$client" -6 route add default via fd00:2::1 metric 2
  fi

  (cd "$dir" && ip netns exec "$server" "$BIN" server "$case" >server.txt 2>&1) &
  local server_pid=$!
  if within_10s test -s "$dir/cert.der"; then
    (cd "$dir" && ip netns exec "$client" "$BIN" client "$case" >client.txt 2>&1) &
    if within_10s grep -qs connected "$dir/client.txt"; then
      sleep "$(cut_offset "$case" "$2")"
      date +%s.%N >"$dir/cut"
      cut "$case" "$client" "$server" "$dir"
      restore "$case" "$client" "$dir" "$server" &
      [[ $case != tcp ]] || tcp_counts "$client" "$server" "$dir" &
    fi
  fi
  wait "$server_pid" && echo pass >"$dir/verdict" || echo fail >"$dir/verdict"
  wait
  ip netns del "$client"
  ip netns del "$server"
}

for case in "${CASES[@]}"; do
  for ((run = 1; run <= RUNS; run++)); do one_run "$case" "$run" & done
done
wait

rx_packets() { awk '/RX:/ { getline; print $2 }' "$1"; }
tcp_report() {
  echo "  server's lte received $(( $(rx_packets "$1/lte-after") - $(rx_packets "$1/lte-before") )) packets after the cut;" \
    "client: $(grep -o 'backoff:[0-9]*\|lost:[0-9]*\|unacked:[0-9]*' "$1/ss" | tr '\n' ' ')"
  grep -h "Tcp\|Ip" "$1/nstat-client" "$1/nstat-server" | awk '{ printf "  %s %s", $1, $2 } END { print "" }'
}

held_report() {
  awk '/counter/ { for (i = 1; i <= NF; i++) if ($i == "packets") { p = $(i + 1); b = $(i + 3) }
         if (/oifname/) { sent = p " packets, " b " bytes"; how = /accept/ ? "let through" : "dropped" }
         else received = p " packets, " b " bytes" }
       END { print "  in the 2 s after the cut the server sent over lte " sent " (" how "), received " received " (IP bytes)" }' "$1/held"
}

held_received() { awk '/iifname/ { for (i = 1; i <= NF; i++) if ($i == "packets") print $(i + 1) }' "$1/held"; }

# A lost-owed-ack run that stayed counts only if nothing of its client's reached the server over lte; a batch needs one that moved.
owed_ack_verdict() {
  if ! grep -q '^LostOwedAck *stayed' "$1/server.txt"; then
    owed_ack_moved=$((owed_ack_moved + 1))
  elif [[ $(held_received "$1") != 0 ]]; then
    echo "  FAIL: stayed, yet the hold counted the client's packets arriving over lte"
    return 1
  fi
}

failed=0
owed_ack_moved=0
for case in "${CASES[@]}"; do
  for ((run = 1; run <= RUNS; run++)); do
    cat "$OUT/$case-$run/server.txt"
    [[ $case != tcp ]] || tcp_report "$OUT/$case-$run"
    [[ ! -f $OUT/$case-$run/held ]] || held_report "$OUT/$case-$run"
    grep -q pass "$OUT/$case-$run/verdict" || failed=1
    [[ $case != lost-owed-ack ]] || owed_ack_verdict "$OUT/$case-$run" || failed=1
  done
done
if [[ " ${CASES[*]} " == *" lost-owed-ack "* ]] && ((owed_ack_moved == 0)); then
  echo "FAIL: no lost-owed-ack run moved first, so none was counted"
  failed=1
fi
echo "each run's output: $OUT"
exit "$failed"
