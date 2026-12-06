#!/usr/bin/env bash
# loop.sh N LOADERS LOG -- cmd...: run cmd N times with LOADERS busy shell loops beside it; one line a run, failures' stderr kept.
n=$1 load=$2 log=$3; shift 3
pids=(); for ((k=0;k<load;k++)); do (while :; do :; done) & pids+=($!); done
trap 'kill ${pids[@]} 2>/dev/null' EXIT
echo "# $(date -u '+%F %T') $(git rev-parse --short HEAD) n=$n loaders=$load cmd: $*" >>"$log"
f=0
for ((i=1;i<=n;i++)); do
  t0=$(date +%s); out=$("$@" 2>&1); rc=$?
  if ((rc)); then f=$((f+1)); echo "run $i FAIL rc=$rc $(( $(date +%s)-t0 ))s: $(grep -E 'FAIL|threw|failed|Error' <<<"$out" | head -5 | tr '\n' '|')" >>"$log"; else echo "run $i ok $(( $(date +%s)-t0 ))s" >>"$log"; fi
done
echo "# total: $f failed of $n" >>"$log"
