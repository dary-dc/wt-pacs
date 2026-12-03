#!/bin/sh
# The fix's cells: parent b390ad038 against 3071ee068 and its A/A, interleaved (the scripts rotate the order a pair).
P=/home/user/arm-parent; C=/home/user/arm-fix; R=rows
for d in 143 300 400; do KEPT_FROM=8 FILL_ONLY=1 DECODE_MS=$d node scroll-half.mjs $P $C $R/half8-d$d-g1.jsonl 7 1 half; done
KEPT_FROM=8 FILL_ONLY=1 DECODE_MS=400 node scroll-half.mjs $P $C $R/half8-d400-g8.jsonl 7 8 half
for k in "25 50" "5 15" "13 37"; do set -- $k; KEPT_FROM=$1 KEPT_TO=$2 FILL_ONLY=1 DECODE_MS=143 node scroll-half.mjs $P $C $R/kept$1-$2-d143-g1.jsonl 5 1 half; done
for c in "143 1 cache" "143 8 cache" "300 1 cache" "300 8 cache" "300 1 wire" "300 8 wire"; do set -- $c; DECODE_MS=$1 node scroll.mjs $P $C $R/d$1-g$2-$3.jsonl 3 $2 $3; done
