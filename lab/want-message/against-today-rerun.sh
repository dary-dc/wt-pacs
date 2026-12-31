#!/usr/bin/env bash
# The Cubic check rerun: rounds from FIRST (200) until each cell has 6 counted pairs, to LAST (215), into OUT.
#   TODAY=release-tree FX=fixtures-dir OUT=rows.jsonl lab/want-message/against-today-rerun.sh
# Stops after 6 rounds if T-cubic is VOID in more than one in four of its visits: list-against-today.md §6.
set -euo pipefail
cd "$(dirname "$0")/../.."
rig() { NODE_PATH=$(npm root -g) node lab/want-message/against-today.mjs; }
verdict() {
  python3 -I - "$OUT" "$1" <<'PY'
import json, sys
from collections import defaultdict
rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
done = int(sys.argv[2])
counted = defaultdict(set)
for r in rows:
    if not r.get("void") and not r.get("error"):
        counted[(r["link"], r["cell"], r["arm"])].add(r["round"])
cubic = [r for r in rows if r["arm"] == "T-cubic"]
if done >= 6 and sum(1 for r in cubic if r.get("void")) * 4 > len(cubic):
    print("stop"); sys.exit()
cells = [("c725", c, "D-cubic", "T-cubic") for c in ("FLICK", "OPEN-SCROLL", "SMALL")] + [("f20", "SMALL", a, "T") for a in ("TS", "D")]
print("enough" if all(len(counted[(l, c, a)] & counted[(l, c, b)]) >= 6 for l, c, a, b in cells) else "more")
PY
}
for k in $(seq "${FIRST:-200}" "${LAST:-215}"); do
  export FIRST=$k RUNS=1 OUT TODAY
  DIR=$FX/dbts ARMS=T-cubic,D-cubic CELLS=FLICK,OPEN-SCROLL LINKS=c725 rig
  DIR=$FX/small FIXTURE=small ARMS=T-cubic,D-cubic CELLS=SMALL LINKS=c725 rig
  DIR=$FX/small FIXTURE=small ARMS=T,TS,D CELLS=SMALL LINKS=f20 rig
  v=$(verdict $((k - 199))); echo "round $k: $v"
  [[ $v == more ]] || break
done
