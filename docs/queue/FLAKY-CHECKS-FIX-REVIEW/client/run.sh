#!/bin/bash
# The fix (after) against the fix with its ask test read through the WebTransport client (variant.diff), the whole suite each run, interleaved, order seeded.
BEFORE=$1; AFTER=$2; OUT=$(pwd)/$3; N=$4; SEED=$5
[ -n "$SKIP" ] || python3 -c "import random; r=random.Random($SEED); print('\n'.join(x for _ in range($N) for x in r.sample(['wtclient','after'],2)))" > $OUT.order
T=transport::server::tests::an_ask_finishes_ahead_of_the_fill_queued_before_it
G=transport::server::tests::a_goodbye_right_after_the_asks_still_gets_every_frame
n=0
while read arm; do
  n=$((n+1)); [ $n -le ${SKIP:-0} ] && continue
  if [ $arm = wtclient ]; then bin=$BEFORE; dir=/tmp/fcr/src-variant/server; else bin=$AFTER; dir=/tmp/fcr/src-47e0cb773/server; fi
  (cd $dir && $bin -q > $OUT.$n.log 2>&1); rc=$?
  t=$(grep -c "^    $T\$" $OUT.$n.log); g=$(grep -c "^    $G\$" $OUT.$n.log)
  res=$(grep "^test result" $OUT.$n.log | head -1)
  echo "$n $arm rc=$rc ask_failed=$t goodbye_failed=$g $res" >> $OUT.rows
  [ $rc = 0 ] && rm $OUT.$n.log
done < $OUT.order
