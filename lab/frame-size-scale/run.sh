#!/usr/bin/env bash
# FRAME-SIZE-SCALE's counted rows: each round runs the three fixtures in turn, P, AA, AB in Williams order in each block.
#   P_BIN=… A_BIN=… DIR=demo-series bash lab/frame-size-scale/run.sh     (from the tree the rows were run in)
set -uo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
OUT=lab/frame-size-scale/rows-1211.jsonl
for k in $(seq "${FIRST:-0}" $(( ${FIRST:-0} + ${RUNS:-5} - 1 ))); do
  for fx in ${FIXTURES:-usb_cine-q8-g8 dbts_b1-q8-g8 dbts_b_max-q8-g8}; do
    PARENT_BIN=$P_BIN AF_BIN=$A_BIN AFLAB_BIN=$A_BIN \
    TREE=$PWD DIR=$DIR ID=$fx NODE_PATH=$(npm root -g) FORMS=${FORMS:-LOSS,LONG} CELLS=J1,J3 ARMS=P,AA,AB \
    FIRST=$k RUNS=1 OUT=$OUT taskset -c 0-2 node lab/ranked-deep-cause/run.mjs
  done
  git add $OUT && git commit -qm "frame-size-scale rows: round $k" && git pull -q --rebase && git push -q origin claude/frame-size-scale
done
echo "run done"
