#!/bin/bash
# arms interleaved in a seeded order: base, tip, mut
out=/tmp/claude-0/loop.tsv; : > $out; : > /tmp/claude-0/loopfails.tsv
for n in $(seq 1 30); do
  for arm in $(printf 'base\ntip\nmut\n' | shuf --random-source=<(yes $n)); do
    d=$arm; [ $arm = tip ] && d=bdf
    s=$(date +%s%N)
    if node /tmp/claude-0/$d/client/transport/downloader.test.mjs > /tmp/claude-0/o.$arm 2>&1; then v=green; else v=red; fi
    printf '%s\t%s\t%s\t%s\n' $n $arm $v $(( ($(date +%s%N)-s)/1000000 )) >> $out
    grep '^FAIL' /tmp/claude-0/o.$arm | sed "s/^/$n\t$arm\t/" >> /tmp/claude-0/loopfails.tsv
  done
done
