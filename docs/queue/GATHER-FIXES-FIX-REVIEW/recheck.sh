#!/bin/bash
# 10 full-suite runs of series-server's unit binary per tree, interleaved, seeded; one row per run.
S=$SCRATCH
python3 -c "import random; r=random.Random(20261223+1); print('\n'.join(x for _ in range(10) for x in r.sample(['base','tip'],2)))" > $S/recheck.order
: > $S/recheck.rows; n=0
while read arm; do
  n=$((n+1))
  bin=$(ls -t $S/t-$arm/debug/deps/series_server-* | grep -v '\.d$' | head -1)
  cd $S/m2-$arm/server
  $bin -q > $S/recheck.$n.log 2>&1; rc=$?
  t=$(grep -c "^    transport::server::tests::an_ask_finishes_ahead_of_the_fill_queued_before_it$" $S/recheck.$n.log)
  echo "$n $arm rc=$rc target_failed=$t $(grep '^test result' $S/recheck.$n.log | head -1)" >> $S/recheck.rows
done < $S/recheck.order
echo DONE
