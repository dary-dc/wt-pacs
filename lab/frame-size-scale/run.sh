#!/usr/bin/env bash
# FRAME-SIZE-SCALE's counted rows: each round runs the three fixtures in turn, P, AA, AB in Williams order in each block.
set -uo pipefail
cd /home/user/rdc
OUT=lab/frame-size-scale/rows-1211.jsonl
for k in $(seq "${FIRST:-0}" $(( ${FIRST:-0} + ${RUNS:-5} - 1 ))); do
  for fx in ${FIXTURES:-usb_cine-q8-g8 dbts_b1-q8-g8 dbts_b_max-q8-g8}; do
    PARENT_BIN=/home/user/tgt-p/release/series-server AF_BIN=/home/user/tgt-a/release/series-server AFLAB_BIN=/home/user/tgt-a/release/series-server \
    TREE=/home/user/rdc DIR=/home/user/demo-series ID=$fx NODE_PATH=$(npm root -g) FORMS=${FORMS:-LOSS,LONG} CELLS=J1,J3 ARMS=P,AA,AB \
    FIRST=$k RUNS=1 OUT=$OUT taskset -c 0-2 node lab/ranked-deep-cause/run.mjs
  done
  git add $OUT && git commit -qm "frame-size-scale rows: round $k" && git pull -q --rebase && git push -q origin claude/frame-size-scale
done
echo "run done"
