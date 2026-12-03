#!/bin/bash
# mut.sh NAME FILE OLD NEW: applies one mutant, runs the controller tests, restores.
cd /home/user/ls
cp "$2" /tmp/claude-0/-home-user-wt-pacs/2b2cf9f7-0bb6-5a1f-9ed5-c2f136f2aee2/scratchpad/bak
python3 -c "
import sys;p,o,n=sys.argv[1:4];s=open(p).read();assert o in s,o;open(p,'w').write(s.replace(o,n,1))" "$2" "$3" "$4" || { echo "NOAPPLY $1"; exit; }
out=$(timeout 60 node client/view/controller.test.mjs 2>&1 | grep -E '^FAIL|passed' | tr '\n' ' ' | cut -c1-200)
cp /tmp/claude-0/-home-user-wt-pacs/2b2cf9f7-0bb6-5a1f-9ed5-c2f136f2aee2/scratchpad/bak "$2"
echo "$1 => ${out:-NO SUMMARY (hung or crashed)}"
