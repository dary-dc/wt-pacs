#!/bin/bash
cd "$(dirname "$0")"
for r in 1 2 3; do
  for v in $(printf "fix\nbase\nonlyF\nonlyH\n" | shuf --random-source=<(yes $r)); do
    out=$( (cd $v/client/transport && timeout 300 node downloader.test.mjs) 2>&1 )
    echo "$r $v exit=$? $(echo "$out" | grep DEPTH | awk '{print $2"="$3"/"$4"/"$5}' | tr '\n' ' ') $(echo "$out" | grep -E '^(FAIL|✗)|failed$' | head -3 | tr '\n' ' ')"
  done
done
