#!/usr/bin/env bash
# usage: mut.sh NAME FILE PYREPLACE_OLD PYREPLACE_NEW TESTCMD
cd /tmp/wt-fix
name=$1 file=$2 old=$3 new=$4; shift 4
python3 - "$file" "$old" "$new" <<'P' || { echo "$name: PATTERN NOT FOUND"; exit 0; }
import sys; p,o,n=sys.argv[1:]; s=open(p).read()
assert s.count(o)==1, s.count(o)
open(p,'w').write(s.replace(o,n))
P
out=$(timeout 300 bash -c "$*" 2>&1); rc=$?
echo "$name: rc=$rc $(echo "$out" | grep -E 'FAIL|failed|AssertionError|not ok' | head -2 | cut -c1-180)"
git checkout -q -- "$file"
