#!/bin/bash
# Stand-in: nginx 1.24.0 on loopback, a TLS site; probes as the watch makes them (fresh curl, 2 s limit), no sleep;
# arm reload: nginx -s reload every 0.25 s; arm none: no reload. Arms interleaved in a seeded order. Out: one row per probe.
S=$1; out=$2; secs=${3:-15}
order=$(python3 -I -c "import random; r=random.Random(20261228); a=['reload','none']*6; r.shuffle(a); print(' '.join(a))")
echo "# order: $order" > $out
b=0
for arm in $order; do
  b=$((b+1))
  if [ $arm = reload ]; then ( end=$((SECONDS+secs)); while [ $SECONDS -lt $end ]; do nginx -c $S/ng/nginx.conf -s reload 2>/dev/null; echo "$EPOCHREALTIME reload" >> $out.reloads; sleep 0.25; done ) & rp=$!; fi
  end=$((SECONDS+secs))
  while [ $SECONDS -lt $end ]; do
    t=$EPOCHREALTIME
    o=$(curl -sk --noproxy '*' --max-time 2 --resolve other.test:8443:127.0.0.1 -o /dev/null -w '%{http_code} h%{http_version} %{time_total}' https://other.test:8443/); rc=$?
    echo "$t $b $arm rc=$rc $o" >> $out
  done
  [ $arm = reload ] && wait $rp
done
