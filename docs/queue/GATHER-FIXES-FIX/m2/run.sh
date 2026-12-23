#!/bin/bash
# 20 full-suite runs of series-server's unit tests per tree, interleaved, order seeded; one row per run.
OUT=$1
python3 -c "import random; r=random.Random(20261222); print('\n'.join(x for _ in range(20) for x in r.sample(['base','tip'],2)))" > $OUT.order
n=0
while read arm; do
  n=$((n+1))
  bin=/tmp/m2-target-$arm/debug/deps/series_server-c227142d39c29f5f
  cd /tmp/m2-$arm/server
  start=$(date +%s.%N)
  $bin -q > $OUT.$n.log 2>&1; rc=$?
  end=$(date +%s.%N)
  t=$(grep -c "an_ask_finishes_ahead_of_the_fill_queued_before_it.*FAILED\|^    transport::server::tests::an_ask_finishes_ahead_of_the_fill_queued_before_it$" $OUT.$n.log)
  res=$(grep "^test result" $OUT.$n.log | head -1)
  echo "$n $arm rc=$rc target_failed=$t secs=$(echo "$end-$start"|bc) $res" >> $OUT.rows
done < $OUT.order
