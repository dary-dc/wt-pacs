# ABBA: merged tree 40ee301cc (B) against claude/eval-release 32a70edcf (A); a third arm C, the parent again, for an A/A.
export CARGO_TARGET_DIR=/home/user/merged/target NODE_PATH=$(npm root -g)
SER=/tmp/claude-0/timing/series/grey200.sbnd; OUT=/tmp/claude-0/rev/timing/rows.jsonl; : > $OUT
declare -A TREE=([A]=/home/user/parent [B]=/home/user/mut [C]=/home/user/parent)
CELLS=("page|" "worker|" "page|--fill 0")
for r in $(seq 1 ${ROUNDS:-20}); do
  if (( r % 2 )); then ORD="A B C"; else ORD="C B A"; fi
  for cell in "${CELLS[@]}"; do
    view=${cell%%|*}; extra=${cell#*|}
    for arm in $ORD; do
      line=$(cd ${TREE[$arm]} && timeout 120 node client/viewer/check.mjs --series $SER --decoder htj2k --client ts --view $view $extra 2>&1 | grep -E 'first exact on screen' | head -1)
      fill=$(sed -n 's/.*fill \([0-9]*\) ms.*/\1/p' <<<"$line"); first=$(sed -n 's/.*first exact on screen \([0-9]*\) ms.*/\1/p' <<<"$line")
      echo "{\"round\":$r,\"arm\":\"$arm\",\"view\":\"$view\",\"mode\":\"${extra:-fill}\",\"fill\":${fill:-null},\"first\":${first:-null}}" >> $OUT
    done
  done
done
