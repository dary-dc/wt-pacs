#!/bin/bash
# $1 mode: spread (8 loops on all cores) | pinned (test and 8 loops on core 0); $2 rounds; arms: head, reverted, interleaved
mode=$1; rounds=$2; shift 2
pin=""; [ "$mode" = pinned ] && pin="taskset -c 0"
pids=""; for i in 1 2 3 4 5 6 7 8; do $pin bash -c 'while :; do :; done' & pids="$pids $!"; done
for r in $(seq $rounds); do for arm in "$@"; do
  f=client/transport/downloader.test.mjs; [ $arm = reverted ] && f=client/transport/downloader.reverted.test.mjs
  t0=$(date +%s.%N); $pin node $f > /tmp/claude-0/out.$$ 2>&1; rc=$?; t1=$(date +%s.%N)
  printf "%s\t%s\t%s\t%s\t%.1fs\t%s\n" "$mode" "$r" "$arm" "$rc" "$(echo "$t1-$t0"|bc)" "$(grep FAIL /tmp/claude-0/out.$$ | cut -c1-100 | sort | uniq -c | tr -s " " | tr "\n" ";")"
done; done
kill $pids
