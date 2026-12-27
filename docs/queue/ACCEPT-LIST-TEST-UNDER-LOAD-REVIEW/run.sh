#!/bin/bash
# parent and fix interleaved, N each, under four busy-loop burners
R=$1; N=${2:-20}; T=transport::server::tests::the_accept_says_list_only_when_offered_or_by_default
B=target/debug/build/series-server/45f7ea0e0a4679e6/out/series_server-45f7ea0e0a4679e6
for i in 1 2 3 4; do (while :; do :; done) & done
trap 'kill $(jobs -p) 2>/dev/null' EXIT
for i in $(seq 1 $N); do
  for v in par fix; do
    (cd /tmp/rv-$v/server && ../$B --exact $T > $R/$v-$i.log 2>&1); echo "$i $v $?" >> $R/rows.txt
  done
done
