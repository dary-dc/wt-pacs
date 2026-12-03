#!/bin/sh
# SCROLL-BACKLOG's own scroll cells, each cell a process, run side by side (timer-driven stand-in, light on the CPU).
P=/home/user/arm-parent; C=/home/user/arm-fix; R=rows
for c in "143 1 cache" "143 8 cache" "300 1 cache" "300 8 cache" "300 1 wire" "300 8 wire"; do set -- $c; DECODE_MS=$1 node scroll.mjs $P $C $R/d$1-g$2-$3.jsonl 3 $2 $3 & done
wait
