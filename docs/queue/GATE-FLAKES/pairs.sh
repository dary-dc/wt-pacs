#!/usr/bin/env bash
# pairs.sh N LOADERS LOG: finger-check parent and fix interleaved, one pair a round, the order alternating.
n=$1 load=$2 log=$3; cd /home/user/wt-pacs
pids=(); for ((k=0;k<load;k++)); do (while :; do :; done) & pids+=($!); done
trap 'kill ${pids[@]} 2>/dev/null' EXIT
echo "# $(date -u '+%F %T') $(git rev-parse --short HEAD) n=$n loaders=$load finger-check parent (finger-parent.mjs = HEAD~1) and fix, interleaved" >>"$log"
for ((i=1;i<=n;i++)); do
  arms=(parent fix); ((i%2)) || arms=(fix parent)
  for a in "${arms[@]}"; do
    f=client/viewer/finger-check.mjs; [[ $a == parent ]] && f=client/viewer/finger-parent.mjs
    out=$(node $f 2>&1); rc=$?
    echo "run $i $a rc=$rc $(grep FAIL <<<"$out" | tr '\n' '|')" >>"$log"
  done
done
echo "# parent failed: $(grep -c ' parent rc=[^0]' "$log"), fix failed: $(grep -c ' fix rc=[^0]' "$log")" >>"$log"
