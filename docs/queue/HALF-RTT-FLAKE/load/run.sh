#!/bin/bash
# Two test binaries, before (claude/release-v0 d38be878b) and after (claude/half-rtt-flake 8726a7862), whole unit-test
# suite each run, arms interleaved in a seeded order; one row per run. Usage: run.sh BEFORE_BIN AFTER_BIN OUT N SEED
B=$1; A=$2; OUT=$3; N=$4; SEED=$5
T=transport::server::tests::the_half_rtt_flight_fits_what_a_client_keeps_undecrypted
python3 -c "import random; r=random.Random($SEED); print('\n'.join(x for _ in range($N) for x in r.sample(['before','after'],2)))" > $OUT.order
n=0
cd /home/user/wt-pacs/server
while read arm; do
  n=$((n+1))
  [ $arm = before ] && bin=$B || bin=$A
  $bin -q > $OUT.$n.log 2>&1; rc=$?
  h=$(grep -c "^    $T\$" $OUT.$n.log)
  failed=$(grep "^    [a-z_:]*$" $OUT.$n.log | sed 's/.*:://' | tr '\n' ' ')
  echo "$n $arm rc=$rc half_rtt_failed=$h failed=[${failed% }] $(grep '^test result' $OUT.$n.log | head -1)" >> $OUT.rows
  [ $h = 0 ] && rm $OUT.$n.log
done < $OUT.order
