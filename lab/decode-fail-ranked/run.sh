#!/usr/bin/env bash
# DECODE-FAIL-RANKED's intervention: arm AB (ranked streams, bbr) on dbts_b1-q8-g8 over LONG, J1 and J3, the client without
# the fix (rdc0, f4590fb47: cause on) and with it (rdc: cause off), the two trees alternating first each round.
set -uo pipefail
OUTD=/home/user/rdc/lab/decode-fail-ranked
mkdir -p $OUTD
for k in $(seq "${FIRST:-0}" $(( ${FIRST:-0} + ${RUNS:-5} - 1 ))); do
  if (( k % 2 )); then trees="rdc rdc0"; else trees="rdc0 rdc"; fi
  for t in $trees; do
    [[ $t == rdc0 ]] && out=$OUTD/rows-on.jsonl || out=$OUTD/rows-off.jsonl
    PARENT_BIN=/home/user/tgt-p/release/series-server AF_BIN=/home/user/tgt-a/release/series-server AFLAB_BIN=/home/user/tgt-a/release/series-server \
    TREE=/home/user/$t DIR=/home/user/demo-series ID=dbts_b1-q8-g8 NODE_PATH=$(npm root -g) FORMS=LONG CELLS=J1,J3 ARMS=AB \
    FIRST=$k RUNS=1 OUT=$out taskset -c 0-2 node /home/user/rdc/lab/ranked-deep-cause/run.mjs
  done
  echo "round $k done $(date -u +%H:%M)"
done
echo "run done"
