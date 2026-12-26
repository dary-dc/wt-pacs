#!/bin/bash
# each answerAll removed in turn from f8dee678c's suite, run with the 11 s wait
rev=f8dee678c
for k in $(seq 1 23); do
  d=$(mktemp -d /tmp/claude-0/rv/m.XXXX)
  git -C /home/user/wt-pacs archive $rev client | tar -x -C $d
  f=$d/client/transport/downloader.test.mjs
  what=$(python3 -I /tmp/claude-0/rv/mut.py $f $k)
  python3 -I - "$f" <<'PY'
import sys; p=sys.argv[1]; s=open(p).read()
head='let fired=0;{const st=globalThis.setTimeout;globalThis.setTimeout=(fn,ms,...a)=>st(ms===10000?(...b)=>{fired++;return fn(...b)}:fn,ms,...a);}\n'
end='process.exit(failed ? 1 : 0);'
s=s.replace('import v8 from "node:v8";',head+'import v8 from "node:v8";',1)
s=s.replace(end,'await new Promise((r)=>setTimeout(r,11000));console.log(`WAIT11 failed=${failed} fired=${fired}`);'+end)
open(p,'w').write(s)
PY
  (cd $d/client/transport && node downloader.test.mjs > out.txt 2>&1); r=$?
  echo "mutant $k | $what | exit=$r | $(grep WAIT11 $d/client/transport/out.txt)"
  rm -rf $d
done
