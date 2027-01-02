#!/usr/bin/env bash
# The W arms, rounds FIRST..FIRST+RUNS-1, into OUT: docs/transport/evidence/w-arms.md §2.
#   TODAY=release-tree WITH1108=tree FX=fixtures-dir FIRST=0 RUNS=1 OUT=rows.jsonl [LINKS=r40,...] [UNTIL=epoch-s] lab/want-message/w-arms.sh
# UNTIL: no round starts unless it can end by then (ROUND_S a round).
set -euo pipefail
cd "$(dirname "$0")/../.."
for k in $(seq "$FIRST" $((FIRST + RUNS - 1))); do
  (( $(date +%s) + ${ROUND_S:-9000} <= ${UNTIL:-9999999999} )) || break
  FIRST=$k RUNS=1 OUT=$OUT TODAY=$TODAY WITH1108=$WITH1108 PER_VISIT=1 ARMS=T,L6,L4,L2,LH,B6,B4,B2,BH \
    ARMS_LINKS="B6,B4,B2,BH:c55,c725,f140" LINKS=${LINKS:-r40,r150,c725,c55,f230,f140} \
    CELLS=${GESTURES:-FLICK,JUMPS,BURST,OPEN-SCROLL,RETURN} DIR=$FX/dbts NODE_PATH=$(npm root -g) taskset -c "${CPU:-0-2}" node lab/want-message/against-today.mjs
done
