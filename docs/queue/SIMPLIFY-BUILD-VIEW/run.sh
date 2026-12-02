# Interleaved, arms rotated each round: the branch (B) against its parent 014822c5e's default, the page view (A), and
# the parent's view worker under the start's four settings (W, what round 2 ran); check.mjs on a 200-frame HTJ2K series.
export CARGO_TARGET_DIR=/home/user/target CHROME_PATH=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome
SER=/tmp/claude-0/timing/series/grey200.sbnd; OUT=${OUT:-/tmp/claude-0/timing/rows.jsonl}
FIX='{"pageDials":true,"viewWorkerFirst":true,"glAfterDial":true,"shortRuns":true}'
declare -A TREE=([A]=/home/user/parent [W]=/home/user/parent [B]=/home/user/view)
declare -A ARGS=([A]="" [W]="--view worker --opts $FIX" [B]="")
ORDERS=("A W B" "B W A" "W B A" "A B W" "B A W" "W A B")
for r in $(seq 1 ${ROUNDS:-12}); do
  ORD=${ORDERS[$(( (r - 1) % 6 ))]}
  for mode in fill demand; do
    extra=$([ $mode = fill ] && echo "--cine" || echo "--fill 0")
    for arm in $ORD; do
      line=$(cd ${TREE[$arm]} && timeout 120 node client/viewer/check.mjs --series $SER --decoder htj2k --client ts ${ARGS[$arm]} $extra 2>&1 | grep -E 'first exact on screen' | head -1)
      fill=$(sed -n 's/.*fill \([0-9]*\) ms.*/\1/p' <<<"$line"); first=$(sed -n 's/.*first exact on screen \([0-9]*\) ms.*/\1/p' <<<"$line"); cine=$(sed -n 's/.*cine \([0-9]*\) frames.*/\1/p' <<<"$line")
      echo "{\"round\":$r,\"arm\":\"$arm\",\"mode\":\"$mode\",\"fill\":${fill:-null},\"first\":${first:-null},\"cine\":${cine:-null}}" >> $OUT
    done
  done
done
echo DONE >> /tmp/claude-0/timing/done
