#!/usr/bin/env bash
# Cell T at 4x, dbts_b1 again: 9 rounds of dbts_b1's three arms, every permutation once (6) then the reversed cycle (3): position and adjacency balanced.
#   lab/client-calls/cell_t_balanced.sh SERIES_DIR ROWS.jsonl   (transferred-buffer-per-frame.md §Cell T at 4×)
set -u
cd "$(dirname "$0")/../.."
DIR=${1:?series dir}; OUT=${2:?rows file}
T=t=dbts_b1-q8-g1:10; S=s=dbts_b1-q8-g1:10:shared; S2=s2=dbts_b1-q8-g1:10:shared
ORDERS=("$T $S $S2" "$T $S2 $S" "$S $T $S2" "$S $S2 $T" "$S2 $T $S" "$S2 $S $T" "$S2 $S $T" "$S $T $S2" "$T $S2 $S")
r=0
for o in "${ORDERS[@]}"; do
  SLOW=4 NODE_PATH=$(npm root -g) node lab/viewer/memory-churn.mjs $DIR 1 $o | python3 -c "
import sys,json
for l in sys.stdin:
  d=json.loads(l); d['round']=$r; print(json.dumps(d))" >> $OUT
  echo "round $r done $(date -u +%H:%M)"
  r=$((r+1))
done
