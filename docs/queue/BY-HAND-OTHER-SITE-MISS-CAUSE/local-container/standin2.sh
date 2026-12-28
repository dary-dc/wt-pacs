#!/bin/bash
# Stand-in 2: as standin.sh, but each reload swaps the config in the cell's order: none -> page with zone -> without -> with -> ...; arm swap vs none.
S=$1; out=$2; secs=${3:-15}
order=$(python3 -I -c "import random; r=random.Random(20261229); a=['swap','none']*6; r.shuffle(a); print(' '.join(a))")
echo "# order: $order" > $out
b=0
for arm in $order; do
  b=$((b+1))
  if [ $arm = swap ]; then ( end=$((SECONDS+secs)); i=0; while [ $SECONDS -lt $end ]; do c=$(echo A B C B C B | cut -d' ' -f$((i%6+1))); i=$((i+1)); cp $S/ng/$c.conf $S/ng/live.conf; nginx -c $S/ng/live.conf -s reload 2>/dev/null; echo "$EPOCHREALTIME $c" >> $out.reloads; sleep 0.25; done; cp $S/ng/A.conf $S/ng/live.conf; nginx -c $S/ng/live.conf -s reload 2>/dev/null ) & rp=$!; fi
  end=$((SECONDS+secs))
  while [ $SECONDS -lt $end ]; do
    t=$EPOCHREALTIME
    o=$(curl -sk --noproxy '*' --max-time 2 --resolve other.test:8443:127.0.0.1 -o /dev/null -w '%{http_code} h%{http_version} %{time_total}' https://other.test:8443/); rc=$?
    echo "$t $b $arm rc=$rc $o" >> $out
  done
  [ $arm = swap ] && wait $rp
done
