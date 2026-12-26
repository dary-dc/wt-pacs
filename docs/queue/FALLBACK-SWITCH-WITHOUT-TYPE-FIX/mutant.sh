#!/bin/bash
# usage: mut.sh NAME  — drops answerAll lines inside NAME's body, runs the 11 s wait variant, prints fails
cd /home/user/wt-pacs/client/transport
n=$1; d=/tmp/claude-0/mut/$n; mkdir -p $d
python3 - "$n" "$d" <<'PY'
import re,sys
n,d=sys.argv[1:]
s=open('downloader.test.mjs').read()
m=re.search(r'^async function %s\(\) \{\n'%n,s,re.M); a=m.end(); e=s.index('\n}\n',a)
b='\n'.join(l for l in s[a:e].split('\n') if 'answerAll(' not in l)
assert b!=s[a:e]
open(d+'/t.mjs','w').write(s[:a]+b+s[e:])
PY
python3 /tmp/claude-0/waitify.py $d/t.mjs downloader.mut-$n.test.mjs
o=$(node downloader.mut-$n.test.mjs 2>&1); echo "$n $(echo "$o" | grep "^after wait") deadlines fired: $(echo "$o" | grep -c ^BEGIN)"
rm downloader.mut-$n.test.mjs
