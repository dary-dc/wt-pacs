#!/bin/sh
# Every arm of LIST-SIMPLEST-SERVER's model, by the page's sight lag and the browser's ack delay (ms), with and without
# frames lost on the page at once; rows without their landing lists. Run from lab/want-message/model of claude/list-two-gains.
set -e
for s in 0 10 50; do for a in 0 25; do for l in none 16,20,590,595; do
  if [ "$l" = none ]; then node runmem.mjs SEEN=$s ACKDELAY=$a; else node runmem.mjs SEEN=$s ACKDELAY=$a LOSE=$l; fi
done; done; done | python3 -c 'import json,sys
for line in sys.stdin:
    r=json.loads(line); r.pop("landed"); r.pop("writes"); print(json.dumps(r))'
