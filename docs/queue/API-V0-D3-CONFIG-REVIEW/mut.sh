#!/bin/bash
# usage: mut.sh NAME FILE PERL_EXPR ; runs consumer + view tests, restores
cd /home/user/wt-pacs
name=$1; file=$2; expr=$3
cp "$file" /tmp/claude-0/mut.bak
perl -0pi -e "$expr" "$file"
if cmp -s "$file" /tmp/claude-0/mut.bak; then echo "$name NOT APPLIED"; exit 2; fi
node client/transport/consumer.test.mjs >/tmp/claude-0/c.out 2>&1; c=$?
node client/view/view.test.mjs >/tmp/claude-0/v.out 2>&1; v=$?
node lab/viewer/levers.test.mjs >/tmp/claude-0/l.out 2>&1; l=$?
cp /tmp/claude-0/mut.bak "$file"
st=SURVIVED; [ $c$v$l != 000 ] && st=KILLED
echo "$name consumer exit $c, view exit $v, levers exit $l  $st  | $(grep -m1 -i 'fail\|not ok' /tmp/claude-0/c.out /tmp/claude-0/v.out | head -1 | cut -c1-150)"
