#!/usr/bin/env bash
# usage: run.sh file old new name
cd /tmp/wt-rev/lab/session-survival
f=$1; cp "$f" /tmp/claude-0/mut/orig
python3 - "$f" "$2" "$3" <<'P'
import sys
p,o,n=sys.argv[1:]
s=open(p).read()
assert s.count(o)==1, f"count {s.count(o)}"
open(p,'w').write(s.replace(o,n))
P
[ $? -ne 0 ] && { echo "$4: NOT APPLIED"; exit; }
if [[ $f == *.py ]]; then PYTHONDONTWRITEBYTECODE=1 python3 -m unittest handover_test >/tmp/claude-0/mut/out 2>&1; else node fetch-range.test.mjs >/tmp/claude-0/mut/out 2>&1; fi
r=$?; cp /tmp/claude-0/mut/orig "$f"
[ $r -ne 0 ] && echo "$4: killed ($(grep -m1 -E 'FAIL:|failed|not ok|ERROR' /tmp/claude-0/mut/out | cut -c1-90))" || echo "$4: SURVIVES"
