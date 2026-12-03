#!/bin/sh
# The review's re-timing: parent b390ad038 against the fix 0d05fb691 and its A/A, interleaved (the scripts rotate the order a pair).
# The partly kept cells one after another, then four scroll cells side by side (a timer-driven stand-in, light on the CPU).
P=/home/user/arm-parent; C=/home/user/arm-fix; R=rows
for d in 143 300 400; do KEPT_FROM=8 FILL_ONLY=1 DECODE_MS=$d node scroll-half.mjs $P $C $R/half8-d$d-g1.jsonl 5 1 half; done
KEPT_FROM=8 FILL_ONLY=1 DECODE_MS=400 node scroll-half.mjs $P $C $R/half8-d400-g8.jsonl 5 8 half
KEPT_FROM=8 FILL_ONLY=1 DECODE_MS=200 node scroll-half.mjs $P $C $R/half8-d200-g1.jsonl 5 1 half
KEPT_FROM=20 KEPT_TO=30 FILL_ONLY=1 DECODE_MS=300 node scroll-half.mjs $P $C $R/kept20-30-d300-g1.jsonl 5 1 half
for c in "143 1 cache" "300 1 cache" "300 1 wire" "300 8 cache"; do set -- $c; DECODE_MS=$1 node scroll.mjs $P $C $R/d$1-g$2-$3.jsonl 3 $2 $3 & done
wait
