#!/bin/bash
# usage: run.sh NAME FILE OLD NEW FEATURES
cd /tmp/claude-0/rev
name=$1 file=$2 old=$3 new=$4 feat=$5
python3 -I - "$file" "$old" "$new" <<'PY' || { echo "$name: not applied"; exit 0; }
import sys
p,o,n=sys.argv[1:]
s=open(p).read()
assert s.count(o)==1, s.count(o)
open(p,'w').write(s.replace(o,n))
PY
out=$(cargo test -q -p series-server $feat --lib 2>&1)
git checkout -q -- "$file"
res=$(echo "$out" | grep -E "test result" | cut -c1-60)
fails=$(echo "$out" | grep -E '^    [a-z_:]+$' | tr '\n' ' ')
err=$(echo "$out" | grep -m1 "^error")
echo "$name: $res $err | $fails"
