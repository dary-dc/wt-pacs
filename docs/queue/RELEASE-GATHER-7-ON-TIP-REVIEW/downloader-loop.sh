#!/bin/bash
# interleaved: tip, release, alternating; seeded order by a fixed alternation starting with a coin from $RANDOM seeded 7
S=$1; RANDOM=7
for i in $(seq 1 30); do
  if (( RANDOM % 2 )); then order="tip rel"; else order="rel tip"; fi
  for a in $order; do
    (cd $S/$a && timeout 120 node client/transport/downloader.test.mjs > $S/run.log 2>&1); rc=$?
    echo "$i $a $rc $(grep -m1 FAIL $S/run.log | cut -c1-160)" >> $S/loop.txt
  done
done
