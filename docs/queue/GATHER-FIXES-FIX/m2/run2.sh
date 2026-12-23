#!/bin/bash
# 20 full-suite runs of series-server's unit tests per tree, interleaved, order seeded; one row per run.
# Trees: /tmp/m2-<arm> with its build in /tmp/m2-target-<arm>.  Usage: run2.sh OUT arm...
OUT=$1; shift
python3 -c "import random,sys; r=random.Random(20261223); a=sys.argv[1:]; print('\n'.join(x for _ in range(20) for x in r.sample(a,len(a))))" "$@" > $OUT.order
n=0
while read arm; do
  n=$((n+1))
  cd /tmp/m2-$arm/server
  /tmp/m2-target-$arm/debug/deps/series_server-c227142d39c29f5f -q > $OUT.$n.log 2>&1; rc=$?
  failed=$(sed -n '/^failures:$/,/^test result/p' $OUT.$n.log | grep -E "^    [a-z_:]+$" | sed 's/.*:://' | sort -u | tr '\n' ' ')
  echo "$n $arm rc=$rc failed=[$failed] $(grep '^test result' $OUT.$n.log | head -1)" >> $OUT.rows
done < $OUT.order
