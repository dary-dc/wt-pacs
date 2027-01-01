#!/usr/bin/env bash
# The stream for each list against one stream and today's asks, block by block: docs/transport/evidence/list-a-stream-each.md §2.
#   FX=fixtures-dir BLOCK=1 lab/want-message/stream-each.sh
set -euo pipefail
cd "$(dirname "$0")/../.."
R=lab/want-message/rows
rig() { ARMS=${ARMS:-TS,D,DS} NODE_PATH=$(npm root -g) node lab/want-message/against-today.mjs; }
case "${BLOCK:-1}" in
  1)
    for k in $(seq 0 11); do
      DIR=$FX/dbts CELLS=FLICK LINKS=c725,r150 FIRST=$k RUNS=1 LOSS=3 OUT=$R/stream-each.jsonl rig
      if (( k < 3 )); then DIR=$FX/dbts CELLS=FLICK LINKS=c725,r150 FIRST=$k RUNS=1 OUT=$R/stream-each.jsonl rig; fi
    done ;;
  2)
    for k in $(seq 0 11); do
      DIR=$FX/dbts CELLS=FLICK LINKS=c725 FIRST=$k RUNS=1 LOSS=1 OUT=$R/stream-each.jsonl rig
      if (( k < 8 )); then
        DIR=$FX/dbts CELLS=BURST LINKS=c725 FIRST=$k RUNS=1 LOSS=3 OUT=$R/stream-each.jsonl rig
        DIR=$FX/small FIXTURE=small CELLS=FLICK LINKS=r150 FIRST=$k RUNS=1 LOSS=3 OUT=$R/stream-each.jsonl rig
        DIR=$FX/dbts CELLS=FLICK LINKS=c725 FIRST=$k RUNS=1 LOSS=3 LOSS_MODEL=ge GE_P=1.03 GE_R=33 OUT=$R/stream-each.jsonl rig
      fi
    done ;;
  4)
    for k in $(seq 300 323); do
      for loss in $( (( k % 2 )) && echo 3 1 || echo 1 3 ); do
        ARMS=D,DS DIR=$FX/dbts CELLS=FLICK LINKS=c725 FIRST=$k RUNS=1 LOSS=$loss OUT=$R/stream-each-fresh.jsonl rig
      done
    done ;;
  3)
    for k in $(seq 0 7); do
      DIR=$FX/dbts CELLS=FLICK LINKS=c725 FIRST=$((100 + k)) RUNS=1 LOSS=3 OUT=$R/stream-each.jsonl rig
      DIR=$FX/dbts CELLS=TURN-CLOCK,JUMPS LINKS=c725 FIRST=$k RUNS=1 LOSS=3 OUT=$R/stream-each.jsonl rig
      DIR=$FX/dbts CELLS=FLICK LINKS=r40 FIRST=$k RUNS=1 LOSS=3 OUT=$R/stream-each.jsonl rig
    done ;;
esac
