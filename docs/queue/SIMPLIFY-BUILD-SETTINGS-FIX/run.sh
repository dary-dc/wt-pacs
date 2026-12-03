# ABBA: merged tree c31ff3dd6 (B) against claude/eval-release ca3383225 (A); C, the parent again, an A/A arm.
export CARGO_TARGET_DIR=/home/user/target NODE_PATH=$(npm root -g)
SER=/tmp/claude-0/timing/series/grey200.sbnd; OUT=${OUT:-rows.jsonl}; : > $OUT
declare -A TREE=([A]=/home/user/parent [B]=/home/user/fix [C]=/home/user/parent)
CELLS=("fill|" "on demand|--fill 0")
for r in $(seq 1 ${ROUNDS:-20}); do
  if (( r % 2 )); then ORD="A B C"; else ORD="C B A"; fi
  for cell in "${CELLS[@]}"; do
    mode=${cell%%|*}; extra=${cell#*|}
    for arm in $ORD; do
      line=$(cd ${TREE[$arm]} && timeout 120 node client/viewer/check.mjs --series $SER --decoder htj2k --client ts $extra 2>&1 | grep -E 'first exact on screen' | head -1)
      fill=$(sed -n 's/.*fill \([0-9]*\) ms.*/\1/p' <<<"$line"); first=$(sed -n 's/.*first exact on screen \([0-9]*\) ms.*/\1/p' <<<"$line")
      echo "{\"round\":$r,\"arm\":\"$arm\",\"mode\":\"$mode\",\"fill\":${fill:-null},\"first\":${first:-null}}" >> $OUT
    done
  done
done
