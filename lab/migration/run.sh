#!/usr/bin/env bash
# Every case RUNS times (5), all side by side, each run in its own two network namespaces: README.md.
#   run.sh [CASE...]    the cases: moves stays reconnects silent-keep-alive silent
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

  (cd "$dir" && ip netns exec "$server" "$BIN" server "$case" >server.txt 2>&1) &
  local server_pid=$!
  if within_10s test -s "$dir/cert.der"; then
    (cd "$dir" && ip netns exec "$client" "$BIN" client "$case" >client.txt 2>&1) &
    if within_10s grep -qs connected "$dir/client.txt"; then
      sleep 2
      ip -n "$client" link del wifi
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

failed=0
for case in "${CASES[@]}"; do
  for ((run = 1; run <= RUNS; run++)); do
    cat "$OUT/$case-$run/server.txt"
    grep -q pass "$OUT/$case-$run/verdict" || failed=1
  done
done
echo "each run's output: $OUT"
exit "$failed"
