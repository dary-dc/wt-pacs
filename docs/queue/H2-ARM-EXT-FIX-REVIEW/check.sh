#!/usr/bin/env bash
# Usage: check.sh NEW OLD  (worktrees of claude/h2-arm-build at 0c167e440 and 1a0028d43); run from the ledger's root.
set -euo pipefail
NEW=$1 OLD=$2 R=rows/h2-2026-12-11 W=$PWD/docs/queue/H2-ARM-RUN/w_ratios.py
cd "$NEW/lab/net-client"
python3 h2_read.py $R/job-D1,$R/d1.txt $R/job-D2,$R/d2.txt | python3 -c "import json,sys;a=json.load(sys.stdin);b=json.load(open('$R/read-policer-10.json'));assert a==b;print('read-policer-10.json equal')"
python3 "$W" "$PWD" $R/job-D1,$R/d1.txt $R/job-D2,$R/d2.txt | diff - $R/read-policer-10-w.txt && echo 'read-policer-10-w.txt equal'
python3 -m pytest -q h2_read_test.py h3_read_test.py scrub_test.py assign_test.py | tail -1
for pair in "A1d a1d A2c a2c" "A1 a1 A2c a2c" "B1 b1 B2 b2" "C1 c1 E2 e2" "D1 d1 D2 d2"; do
  set -- $pair
  for t in "$NEW" "$OLD"; do (cd "$t/lab/net-client" && python3 h2_read.py $R/job-$1,$R/$2.txt $R/job-$3,$R/$4.txt | python3 -c "import json,sys;print(json.dumps(json.load(sys.stdin)['held'],sort_keys=True))"); done | python3 -c "
import json,sys;n,o=[json.loads(l) for l in sys.stdin];print('$1+$3 held moved:',{k:(o.get(k),n.get(k)) for k in set(n)|set(o) if n.get(k)!=o.get(k)})"
done
