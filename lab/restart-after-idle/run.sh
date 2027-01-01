#!/usr/bin/env bash
# The restart after idle against its parent on the rig of claude/list-a-stream-each at 65bd28db8d (lab/want-message/against-today.mjs),
# interleaved: each round visits each (link, cell, loss, arm) on both trees, the tree order alternated by round.
#   PAR=<tree at 65bd28db8d> FIX=<the same with the fix> FX=<fixtures, dbts/ in it> ROWS=<out dir> [K0=0] [K1=11] [C725_ROUNDS=6]
#   docs/transport/evidence/restart-after-idle.md §1
set -u
: "${PAR:?} ${FIX:?} ${FX:?} ${ROWS:?}"
visit() { # tree link cell loss arm k
  local t=$1 v ; v=$(basename "$1") ; local o=$ROWS/$v.jsonl
  ( cd "$t" && env ${4:+LOSS=$4} DIR="$FX/dbts" ARMS=$5 CELLS=$3 LINKS=$2 FIRST=$6 RUNS=1 OUT="$o" NODE_PATH="$(npm root -g)" timeout 400 node lab/want-message/against-today.mjs ) 2>&1 | grep -v "^$" | tail -1
  local d=$ROWS/raw/$3-$2-${4:-0}-$6-$5-$v; mkdir -p "$d"
  gzip -c "$t/target/against-today/queue.log" > "$d/queue.log.gz"; cp "$t/target/against-today/drops.log" "$d/drops.log"
}
pair() { if (( $5 % 2 == 0 )); then visit "$PAR" "$@"; visit "$FIX" "$@"; else visit "$FIX" "$@"; visit "$PAR" "$@"; fi; }
for k in $(seq "${K0:-0}" "${K1:-11}"); do
  for loss in 3 ""; do for arm in D DS; do pair r40 FLICK "$loss" $arm "$k"; done; done
  if (( k - ${K0:-0} < ${C725_ROUNDS:-6} )); then for cell in FLICK JUMPS; do for arm in D DS; do pair c725 $cell 3 $arm "$k"; done; done; fi
  echo "round $k done $(date -u +%H:%M)"
done
echo RUN DONE
