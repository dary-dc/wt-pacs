#!/bin/bash
# rep.sh BIN N PAR FILTER [--exact]: run BIN's FILTER N times, PAR at a time; print pass/fail counts and failures' messages
BIN=$1; N=$2; PAR=$3; shift 3
OUT=$(mktemp -d)
seq 1 $N | xargs -P $PAR -I{} sh -c "\"$BIN\" $* $TT > $OUT/{}.log 2>&1; echo \$? > $OUT/{}.rc"
pass=0; fail=0
for i in $(seq 1 $N); do if [ "$(cat $OUT/$i.rc)" = 0 ]; then pass=$((pass+1)); else fail=$((fail+1)); grep -h "panicked\|assert\|left:\|right:" $OUT/$i.log | head -3; fi; done
grep -h "test result" $OUT/1.log
echo "passed $pass of $N, failed $fail ($PAR at a time)"
