#!/usr/bin/env bash
# Every set of lists only against today, rounds FIRST..FIRST+RUNS-1, into OUT: docs/transport/evidence/lists-only-against-today.md §2.
#   TODAY=release-tree FX=fixtures-dir FIRST=0 RUNS=1 OUT=rows.jsonl [LINKS=r40,...] [UNTIL=epoch-s] lab/want-message/against-today.sh
#   PAIR=demo-series-dir VIEW=id instead of FX: the press cells on an AV1 view and its exact series
# UNTIL: no round starts unless it can end by then (ROUND_S a round).
set -euo pipefail
cd "$(dirname "$0")/../.."
GESTURES=${GESTURES:-JUMP,NORMAL,RUN,FLICK,JUMPS,TURN-CLOCK,BURST,OPEN-SCROLL,RETURN}
rig() { NODE_PATH=$(npm root -g) node lab/want-message/against-today.mjs; }
for k in $(seq "$FIRST" $((FIRST + RUNS - 1))); do
  (( $(date +%s) + ${ROUND_S:-7200} <= ${UNTIL:-9999999999} )) || break
  export FIRST=$k RUNS=1 OUT TODAY ARMS=T,L6,L2 LINKS=${LINKS:-r40,r150,c725,c55,f230,f140}
  # PAIR: the lossless press alone, the browser's decoders kept off the relay's core: docs/transport/evidence/lists-only-exact-press.md.
  if [[ -n ${PAIR:-} ]]; then export PAIR VIEW; CELLS=PRESS,PRESS-FILL taskset -c 0-2 env NODE_PATH="$(npm root -g)" node lab/want-message/against-today.mjs; continue; fi
  DIR=$FX/dbts CELLS=$GESTURES rig
  DIR=$FX/small FIXTURE=small CELLS=SMALL rig
done
