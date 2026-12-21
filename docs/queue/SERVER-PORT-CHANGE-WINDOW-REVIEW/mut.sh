#!/usr/bin/env bash
# usage: mut.sh NAME FILE OLD NEW  -- apply, run tests, revert
set -u
cd /tmp/wt-rev
name=$1 file=$2 old=$3 new=$4
python3 - "$file" "$old" "$new" <<'PY'
import sys
p,o,n=sys.argv[1:]
s=open(p).read()
assert s.count(o)==1, f"not unique: {o}"
open(p,'w').write(s.replace(o,n))
PY
cargo test -p series-server --lib --quiet -- congestion_window --nocapture --test-threads=1 > /tmp/rev/mut-$name.txt 2>&1
echo "$name exit $? :: $(grep -E 'test result' /tmp/rev/mut-$name.txt) :: $(grep -o 'panicked.*' /tmp/rev/mut-$name.txt | head -2 | cut -c1-80 | paste -sd'|') :: $(grep -A1 'panicked' /tmp/rev/mut-$name.txt | grep -v panicked | head -2 | cut -c1-110 | paste -sd'|')"
git checkout -q -- "$file"
