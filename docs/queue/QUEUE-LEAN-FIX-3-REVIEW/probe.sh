#!/bin/bash
# usage: probe.sh <label> <line to insert after item 4 (printf-escaped)>; runs before.py and new.py on a scratch commit
S=${S:?scratch dir holding wl/ (a worktree of the ledger) and the scripts before.py new.py ...}
git checkout -q --detach origin/claude/work-ledger
printf '# probe\n\n## Rows\n\n| row | not before | needs | output | latest |\n| --- | --- | --- | --- | --- |\n| PROBE-ROW | 12-10 00:00 | — | x | 12-11 00:00 |\n' > docs/queue-2026-12-10.md
line=$(printf -- "$2")
python3 - "$line" <<'PY'
import sys
p="docs/lines/coordination.md"; t=open(p).read()
anchor="\n\nA new queue file is added here"
t=t.replace(anchor, "\n"+sys.argv[1]+anchor,1); open(p,"w").write(t)
PY
git add -A; git -c user.name=x -c user.email=x@x commit -qm probe; rev=$(git rev-parse HEAD)
for s in ${SCRIPTS:-before new}; do o=$(python3 -I $S/$s.py $rev "2026-12-10 15:00" 2>&1); rc=$?
  if grep -q PROBE-ROW <<<"$o"; then r=listed; elif grep -q '^check' <<<"$o"; then r=check; else r="NOT-LISTED"; fi
  printf '%-4s %-7s %-10s rc=%s n=%s\n' "$1" $s "$r" $rc $(grep -c 'not before' <<<"$o"); done
git checkout -q --detach origin/claude/work-ledger
