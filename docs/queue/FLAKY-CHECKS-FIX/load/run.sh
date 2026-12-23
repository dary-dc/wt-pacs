#!/bin/bash
# One tree, three arms interleaved, order seeded; one row per run. full: the whole unit-test binary;
# no629: the same less #629's two wire tests; alone: the ask test by itself.
BIN=$1; OUT=$(pwd)/$2; N=$3; SEED=$4
python3 -c "import random; r=random.Random($SEED); print('\n'.join(x for _ in range($N) for x in r.sample(['full','no629','alone'],3)))" > $OUT.order
T=transport::server::tests::an_ask_finishes_ahead_of_the_fill_queued_before_it
G=transport::server::tests::a_goodbye_right_after_the_asks_still_gets_every_frame
F=transport::server::tests::a_fin_mid_fill_ends_the_fill_at_its_next_frame
n=0
cd /home/user/wt-pacs/server
while read arm; do
  n=$((n+1))
  case $arm in
    full) args="";;
    no629) args="--skip $G --skip $F";;
    alone) args="$T --exact";;
  esac
  $BIN -q $args > $OUT.$n.log 2>&1; rc=$?
  t=$(grep -c "^    $T\$" $OUT.$n.log); g=$(grep -c "^    $G\$" $OUT.$n.log)
  res=$(grep "^test result" $OUT.$n.log | head -1)
  echo "$n $arm rc=$rc ask_failed=$t goodbye_failed=$g $res" >> $OUT.rows
  [ $rc = 0 ] && rm $OUT.$n.log
done < $OUT.order
