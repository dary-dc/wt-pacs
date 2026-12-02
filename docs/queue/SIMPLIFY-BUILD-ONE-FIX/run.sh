# ABBA rounds: claude/simplify-build-one merged with the tip (B, tB) against the claude/eval-release tip (A, tA);
# an A/A on page fill against a second worktree of the tip (A2, tA2). Three worktrees, none shared. check.mjs, 200-frame HTJ2K series.
S=$SCRATCH
export CARGO_TARGET_DIR=/home/user/target NODE_PATH=$(npm root -g)
SER=$S/timing/series/grey200.sbnd; OUT=${OUT:-$S/timing/rows.jsonl}
declare -A TREE=([A]=$S/tA [B]=$S/tB [A2]=$S/tA2)
CELLS=("page|A|B" "worker|A|B" "page|A|A2")
for r in $(seq ${FROM:-1} ${ROUNDS:-60}); do
  for cell in "${CELLS[@]}"; do
    IFS='|' read -r view x y <<<"$cell"
    if (( r % 2 )); then ORD="$x $y"; else ORD="$y $x"; fi
    for arm in $ORD; do
      line=$(cd ${TREE[$arm]} && timeout 120 node client/viewer/check.mjs --series $SER --decoder htj2k --client ts --view $view 2>&1 | grep -E 'first exact on screen' | head -1)
      fill=$(sed -n 's/.*fill \([0-9]*\) ms.*/\1/p' <<<"$line"); first=$(sed -n 's/.*first exact on screen \([0-9]*\) ms.*/\1/p' <<<"$line")
      echo "{\"round\":$r,\"pair\":\"$x$y\",\"arm\":\"$arm\",\"view\":\"$view\",\"fill\":${fill:-null},\"first\":${first:-null}}" >> $OUT
    done
  done
done
echo DONE >> $S/timing/done
