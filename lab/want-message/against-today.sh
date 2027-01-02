#!/usr/bin/env bash
# Every set of lists only against today, rounds FIRST..FIRST+RUNS-1, into OUT: docs/transport/evidence/lists-only-against-today.md §2.
#   TODAY=release-tree FX=fixtures-dir FIRST=0 RUNS=1 OUT=rows.jsonl [LINKS=r40,...] [ARMS=T,L6,L2] [CONGESTION=...] [UNTIL=epoch-s] lab/want-message/against-today.sh
# UNTIL: no round starts unless it can end by then (ROUND_S a round).
set -euo pipefail
cd "$(dirname "$0")/../.."
GESTURES=${GESTURES:-JUMP,NORMAL,RUN,FLICK,JUMPS,TURN-CLOCK,BURST,OPEN-SCROLL,RETURN}
rig() { NODE_PATH=$(npm root -g) taskset -c "${CPU:-0-2}" node lab/want-message/against-today.mjs; }  # Chromium inherits the cores; the relay alone on 3
for k in $(seq "$FIRST" $((FIRST + RUNS - 1))); do
  (( $(date +%s) + ${ROUND_S:-7200} <= ${UNTIL:-9999999999} )) || break
  export FIRST=$k RUNS=1 OUT TODAY ARMS=${ARMS:-T,L6,L2} LINKS=${LINKS:-r40,r150,c725,c55,f230,f140}
  DIR=$FX/dbts CELLS=$GESTURES rig
  DIR=$FX/small FIXTURE=small CELLS=SMALL rig
done
