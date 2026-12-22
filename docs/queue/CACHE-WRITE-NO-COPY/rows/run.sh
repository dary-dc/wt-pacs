#!/usr/bin/env bash
# Interleaved rounds: parent (A) and fix (B), order from random.Random(20261222).
set -u
export CARGO_TARGET_DIR=/tmp/cw/target NODE_PATH=$(npm root -g)
order=$(python3 -c "import random; o=list('AAAAAABBBBBB'); random.Random(20261222).shuffle(o); print(''.join(o))")
echo "order $order" >> /tmp/cw/rows/log.txt
n=0
for arm in $(echo $order | grep -o .); do
  n=$((n+1)); tree=$([ $arm = A ] && echo parent || echo fix)
  echo "$(date -u +%FT%TZ) round $n arm $arm start" >> /tmp/cw/rows/log.txt
  if node /tmp/cw/$tree/lab/waste-client/count.mjs --series /tmp/cw/series/ct.sbnd --rounds 1 --out /tmp/cw/rows/$tree.jsonl >> /tmp/cw/rows/run.log 2>&1; then
    echo "$(date -u +%FT%TZ) round $n arm $arm ok" >> /tmp/cw/rows/log.txt
  else
    echo "$(date -u +%FT%TZ) round $n arm $arm MISS exit $?" >> /tmp/cw/rows/log.txt
  fi
done
echo end >> /tmp/cw/rows/log.txt
