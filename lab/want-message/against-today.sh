#!/usr/bin/env bash
# Every set of the list against today, rounds FIRST..FIRST+RUNS-1, into OUT: docs/transport/evidence/list-against-today.md §2.
#   TODAY=release-tree FX=fixtures-dir FIRST=0 RUNS=1 OUT=rows.jsonl [UNTIL=epoch-s] lab/want-message/against-today.sh
# UNTIL: no round starts unless it can end by then (ROUND_S a round, 5400 s by the pilot).
set -euo pipefail
cd "$(dirname "$0")/../.."
GESTURES=JUMP,NORMAL,RUN,FLICK,JUMPS,TURN-CLOCK,BURST,OPEN-SCROLL
rig() { NODE_PATH=$(npm root -g) node lab/want-message/against-today.mjs; }
for k in $(seq "$FIRST" $((FIRST + RUNS - 1))); do
  (( $(date +%s) + ${ROUND_S:-5400} <= ${UNTIL:-9999999999} )) || break
  export FIRST=$k RUNS=1 OUT TODAY
  DIR=$FX/dbts ARMS=T,TS,D CELLS=$GESTURES LINKS=r40,r150,f20 rig
  DIR=$FX/dbts ARMS=T,TS,D,T-cubic,D-cubic CELLS=$GESTURES LINKS=c725 rig
  DIR=$FX/small FIXTURE=small ARMS=T,TS,D CELLS=SMALL LINKS=r40,r150,f20 rig
  DIR=$FX/small FIXTURE=small ARMS=T,TS,D,T-cubic,D-cubic CELLS=SMALL LINKS=c725 rig
done
