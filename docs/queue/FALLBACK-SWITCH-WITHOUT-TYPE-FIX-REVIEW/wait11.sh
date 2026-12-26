#!/bin/bash
# usage: wait11.sh REV [plain] — the downloader suite at REV, with an 11 s wait before its exit (unless plain)
set -e
rev=$1; d=$(mktemp -d /tmp/claude-0/rv/t.XXXX)
git -C /home/user/wt-pacs archive $rev client | tar -x -C $d
f=$d/client/transport/downloader.test.mjs
if [ "$2" != plain ]; then
python3 -I - "$f" <<'PY'
import sys; p=sys.argv[1]; s=open(p).read()
head='let fired=0;{const st=globalThis.setTimeout;globalThis.setTimeout=(fn,ms,...a)=>st(ms===10000?(...b)=>{fired++;return fn(...b)}:fn,ms,...a);}\n'
end='process.exit(failed ? 1 : 0);'
assert s.count(end)==1
s=s.replace('import v8 from "node:v8";',head+'import v8 from "node:v8";',1)
s=s.replace(end,'await new Promise((r)=>setTimeout(r,11000));console.log(`WAIT11 failed=${failed} fired=${fired}`);'+end)
open(p,'w').write(s)
PY
fi
cd $d/client/transport && { node downloader.test.mjs > out.txt 2>&1; echo "exit=$?" >> out.txt; } || true
echo "FAIL-lines=$(grep -c FAIL out.txt)"; grep "WAIT11\|^exit=" out.txt; rm -rf $d
