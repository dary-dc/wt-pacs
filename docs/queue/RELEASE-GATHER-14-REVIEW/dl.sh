#!/bin/bash
# Downloader mutants on the joined tree, each alone, the suite run, restored.
cd /tmp/wt-r14
F=client/transport/downloader.js
mut() { name=$1; o=$2; n=$3
  python3 -I -c 'import sys;f,o,n=sys.argv[1:];s=open(f).read();assert s.count(o)==1,o;open(f,"w").write(s.replace(o,n))' "$F" "$o" "$n" || { echo "$name: not applied"; return; }
  out=$(timeout 300 node client/transport/downloader.test.mjs 2>&1); rc=$?
  echo "$name: exit $rc | $(echo "$out" | grep -iE 'FAIL|not ok|TypeError|failed' | head -3 | cut -c1-220 | tr '\n' ' ')"
  git checkout -q -- "$F"; }
out=$(timeout 300 node client/transport/downloader.test.mjs 2>&1); echo "baseline: exit $? | $(echo "$out" | tail -1 | cut -c1-40) ... $(echo "$out" | tail -1 | tail -c 60)"
mut "D1 (1034) a closed session's re-dial skipped: guard 'session && !closed' -> 'session'" 'if (session && !session.stats().closed) return;' 'if (session) return;'
mut "D2 (1034) a dial overtaken by a newer epoch adopted" 'if (ep !== epoch) return void next.close();' ''
mut "D3 (1037) the hang timer armed on the second outstanding frame, not the first" 'if (++d.outstanding === 1) arm(d);' 'if (++d.outstanding === 2) arm(d);'
mut "D4 (1037) a decoder that never came up not failed" 'if (d.lost) return void fail(index, `exact decoder ${d.id} never came up`);' ''
git status --short
