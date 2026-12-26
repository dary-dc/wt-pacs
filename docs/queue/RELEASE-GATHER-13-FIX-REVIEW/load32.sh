#!/bin/bash
# Rounds of 16 concurrent suite runs per tree, the trees' order in each round drawn from a seeded RANDOM.
S=$1; OUT=$S/load32.tsv; echo -e "round\ttree\trun\tfailed_checks" > $OUT; RANDOM=13
for r in 1 2 3; do
  if (( RANDOM % 2 )); then order="old new"; else order="new old"; fi
  for t in $order; do
    for i in $(seq 32); do (cd $S/$t/client/transport && node downloader.test.mjs > $S/out.$t.$r.$i 2>&1) & done
    wait
    for i in $(seq 32); do echo -e "$r\t$t\t$i\t$(grep '^FAIL' $S/out.$t.$r.$i | cut -c1-60 | paste -sd'|')" >> $OUT; done
  done
done
