#!/bin/bash
# mix.sh N PAR FILTER BIN...: N runs of each BIN, interleaved in one pool PAR at a time; counts per BIN
N=$1; PAR=$2; F=$3; shift 3; OUT=$(mktemp -d)
for i in $(seq 1 $N); do for b in "$@"; do echo "$b $i"; done; done | xargs -P $PAR -L1 sh -c '"$0" '"$F"' --exact > '"$OUT"'/$(basename $0).$1.log 2>&1; echo $? > '"$OUT"'/$(basename $0).$1.rc'
for b in "$@"; do n=$(basename $b); f=$(grep -lv '^0$' $OUT/$n.*.rc | wc -l); echo "$n: failed $f of $N; $(grep -h 'panicked at' $OUT/$n.*.log | sed 's/.*panicked at //' | sort | uniq -c | tr '\n' ' ')"; grep -h -A1 'panicked at' $OUT/$n.*.log | grep -v panicked | sort | uniq -c; done
