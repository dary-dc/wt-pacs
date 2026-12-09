#!/bin/bash
# usage: probe.sh <label> <line-to-insert-or-empty> <now> [sed-expr-on-coordination]
set -u
L="$1"; LINE="$2"; NOW="$3"; SEDX="${4:-}"
W=/tmp/claude-0/rv/wt; BASE=4fc593ed1
rm -rf $W; git -C /tmp/claude-0/wl worktree prune; git -C /tmp/claude-0/wl worktree add -q --detach $W $BASE
cd $W
printf '# probe\n\n## Rows\n\n| row | not before | needs | output | latest |\n| --- | --- | --- | --- | --- |\n| PROBE-ROW | 12-09 00:00 | — | x | 12-12 12:00 |\n' > docs/queue-2026-12-12.md
if [ -n "$LINE" ]; then python3 - "$LINE" <<'PY'
import sys; p="docs/lines/coordination.md"; s=open(p).read()
anchor="\n\nA new queue file is added here"
s=s.replace(anchor, "\n"+sys.argv[1]+anchor,1); open(p,"w").write(s)
PY
fi
[ -n "$SEDX" ] && sed -i "$SEDX" docs/lines/coordination.md
git add -A; git -c user.name=x -c user.email=x@x commit -qm probe
for s in before fixed suggest; do
  o=$(TZ=UTC python3 -I $( [ $s = suggest ] && echo /tmp/claude-0/rv/due-suggest.py || echo /tmp/claude-0/wl/docs/queue/QUEUE-LEAN-FIX-2/due-$s.py ) HEAD "$NOW" 2>&1); rc=$?
  printf '  %-6s rc=%d rows=%d probe-row=%d client-rows=%d %s\n' $s $rc "$(grep -c ' | not before' <<<"$o")" "$(grep -c PROBE-ROW <<<"$o")" "$(grep -c '^client-2026-12-09 ' <<<"$o")" "$(grep '^check' <<<"$o"|cut -c1-90)"
done
