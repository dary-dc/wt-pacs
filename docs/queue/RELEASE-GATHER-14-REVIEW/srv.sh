#!/bin/bash
# Server mutants on the joined tree, each alone, the named tests run, restored.
cd /tmp/wt-r14
F=server/src/transport/server.rs
T="established_place dials_that_never_answer exact_frames_read_and_unsent_are_bounded raw_quic_sessions_count"
run() { for t in $T; do cargo test -q -p series-server --lib -- $t 2>&1 | grep -E "^test result|FAILED|panicked" | head -2 | sed "s|^|  $t: |"; done; }
echo "== baseline"; run
echo "== S1 (1029): WebTransport place.established() removed"
python3 -I - $F <<'PY'
import sys;f=sys.argv[1];s=open(f).read();o="    place.established();\n    if !sessions.origins.admit";assert s.count(o)==1;open(f,'w').write(s.replace(o,"    if !sessions.origins.admit"))
PY
run; git checkout -q -- $F
echo "== S2 (1026): the planner always told there is exact room"
python3 -I - $F <<'PY'
import sys;f=sys.argv[1];s=open(f).read();o="plan.next(pipeline.exact_room(),";assert s.count(o)==1;open(f,'w').write(s.replace(o,"plan.next(true,"))
PY
run; git checkout -q -- $F
git status --short
