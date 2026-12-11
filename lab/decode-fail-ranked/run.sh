#!/usr/bin/env bash
# DECODE-FAIL-RANKED's intervention: arm AB (ranked streams, bbr) on dbts_b1-q8-g8 over LONG, J1 and J3, the client
# without the fix (ON_TREE, cause on) and with it (OFF_TREE, cause off), the two alternating first each round.
#
#   ON_TREE=… OFF_TREE=… PARENT_BIN=… AF_BIN=… DIR=demo-series RUNS=15 bash lab/decode-fail-ranked/run.sh
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
for k in $(seq "${FIRST:-0}" $(( ${FIRST:-0} + ${RUNS:-5} - 1 ))); do
  if (( k % 2 )); then trees="off on"; else trees="on off"; fi
  for t in $trees; do
    [[ $t == on ]] && tree=$ON_TREE || tree=$OFF_TREE
    AFLAB_BIN=$AF_BIN TREE=$tree ID=dbts_b1-q8-g8 NODE_PATH=$(npm root -g) FORMS=LONG CELLS=J1,J3 ARMS=AB \
      FIRST=$k RUNS=1 OUT="$HERE/rows-$t.jsonl" taskset -c 0-2 node "$HERE/../ranked-deep-cause/run.mjs"
  done
  echo "round $k done $(date -u +%H:%M)"
done
echo "run done"
