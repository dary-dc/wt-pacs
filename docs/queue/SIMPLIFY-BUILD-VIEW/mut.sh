#!/usr/bin/env bash
# mut.sh FILE TEST "old" "new" — apply one mutation, run the test, restore; prints KILLED or SURVIVED.
f=$1; t=$2; cp "$f" "$f.orig"
python3 - "$f" "$3" "$4" <<'P'
import sys; p,a,b=sys.argv[1:]; s=open(p).read(); assert a in s, "mutation site missing: "+a; open(p,'w').write(s.replace(a,b,1))
P
if timeout 300 node "$t" >/tmp/claude-0/mut.out 2>&1; then r=SURVIVED; else r=KILLED; fi
mv "$f.orig" "$f"; echo "$r: $f: $3 -> $4 ($(grep -m1 FAIL /tmp/claude-0/mut.out | cut -c1-90))"
