# ABBA-interleaved: this branch (B) against its parent 014822c5e (A), SIMPLIFY-BUILD-ONE: copied from SIMPLIFY-BUILD-SETTINGS, trees parent and sbs = claude/simplify-build-one, viewer check.mjs on a 200-frame HTJ2K series.
export CARGO_TARGET_DIR=/home/user/target CHROME_PATH=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome
SER=/tmp/claude-0/timing/series/grey200.sbnd; OUT=/tmp/claude-0/timing/rows.jsonl
declare -A TREE=([A]=/home/user/parent [B]=/home/user/sbs)
CELLS=("page|" "worker|" "page|--fill 0")
for r in $(seq 1 ${ROUNDS:-10}); do
  if (( r % 2 )); then ORD="A B"; else ORD="B A"; fi
  for cell in "${CELLS[@]}"; do
    view=${cell%%|*}; extra=${cell#*|}
    for arm in $ORD; do
      line=$(cd ${TREE[$arm]} && timeout 120 node client/viewer/check.mjs --series $SER --decoder htj2k --client ts --view $view $extra 2>&1 | grep -E 'first exact on screen' | head -1)
      fill=$(sed -n 's/.*fill \([0-9]*\) ms.*/\1/p' <<<"$line"); first=$(sed -n 's/.*first exact on screen \([0-9]*\) ms.*/\1/p' <<<"$line")
      echo "{\"round\":$r,\"arm\":\"$arm\",\"view\":\"$view\",\"mode\":\"${extra:-fill}\",\"fill\":${fill:-null},\"first\":${first:-null}}" >> $OUT
    done
  done
done
echo DONE >> /tmp/claude-0/timing/done
