#!/usr/bin/env bash
# The reviewer's mutants: each a temporary edit in this worktree, reverted after its 3 runs.
set -u
cd /tmp/rev/lab/migration
one() {  # title, file, sed expression, case
  echo "## $1: RUNS=3 ./run.sh $4"
  sed -i "$3" "$2"; git diff --stat -- "$2" | head -1
  [[ $2 == src/main.rs ]] && cargo build -q 2>&1 | tail -3
  RUNS=3 timeout 300 ./run.sh "$4" 2>&1 | grep -E '^[A-Z][a-zA-Z]+ +(pass|FAIL)|IpOut|lte received'
  git checkout -q -- "$2"
  echo
}
one "lte back after 4 s, not 1 s" run.sh 's/\*) echo 1 ;; esac/*) echo 4 ;; esac/' gap-short
one "idle limit 6 s, not 3 s" src/main.rs 's/IDLE_TIMEOUT: Duration = Duration::from_secs(3)/IDLE_TIMEOUT: Duration = Duration::from_secs(6)/' gap-long
one "keep-alive 3.5 s, past the 3 s idle limit" src/main.rs 's/KEEP_ALIVE: Duration = Duration::from_millis(1500)/KEEP_ALIVE: Duration = Duration::from_millis(3500)/' gap-reader
one "the client bound to its wifi address" src/main.rs 's/Case::Stays | Case::Reconnects)/Case::Stays | Case::Reconnects | Case::RouteMoves)/' route-moves
one "wifi back with another address, 10.1.0.3" run.sh 's|ip -n "$client" link set wifi up$|ip -n "$client" addr flush dev wifi; ip -n "$client" addr add 10.1.0.3/24 dev wifi; ip -n "$client" link set wifi up|' same-address
one "tcp: wifi down and back up after 1 s, not deleted" run.sh 's|tcp) ip -n "$3" -s link show lte >"$4/lte-before"; ip -n "$client" link del wifi ;;|tcp) ip -n "$3" -s link show lte >"$4/lte-before"; ip -n "$client" link set wifi down; (sleep 1; ip -n "$client" link set wifi up; ip -n "$client" route add default via 10.1.0.1 metric 1) \& ;;|' tcp
cargo build -q
