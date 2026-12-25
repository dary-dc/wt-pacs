#!/bin/bash
# usage: runs.sh OUT N LOOPS [taskset-cpus]; interleaves head and reverted (seeded order), raw rows to OUT
S=$(dirname "$0"); OUT=$1; N=$2; L=$3; CPU=$4
for i in $(seq $L); do ${CPU:+taskset -c $CPU} sh -c 'while :; do :; done' & done
trap 'kill $(jobs -p) 2>/dev/null' EXIT
echo "run,arm,rc,seconds,guard_lines" > $OUT
RANDOM=903
for i in $(seq $N); do
  if (( RANDOM % 2 )); then arms="head rev"; else arms="rev head"; fi
  for a in $arms; do
    d=/home/user/wt-pacs; [ $a = rev ] && d=$S/rev
    t0=$(date +%s.%N)
    (cd $d && ${CPU:+taskset -c $CPU} timeout 300 node client/transport/downloader.test.mjs > $S/log-$a-$i.txt 2>&1); rc=$?
    t1=$(date +%s.%N)
    g=$(grep -c "answered nothing" $S/log-$a-$i.txt)
    echo "$i,$a,$rc,$(echo "$t1-$t0"|bc),$g" >> $OUT
  done
done
