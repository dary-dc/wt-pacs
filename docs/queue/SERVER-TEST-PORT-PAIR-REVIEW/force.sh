#!/bin/bash
# Narrow the ephemeral range, hold TCP on half of it, run one serving() test N times per arm, interleaved.
S=$1; N=$2; T=$3
echo "40000 40019" > /proc/sys/net/ipv4/ip_local_port_range
python3 -I -c '
import socket,time
ss=[]
for p in range(40000,40020,2):
    s=socket.socket(); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); s.bind(("127.0.0.1",p)); s.listen(); ss.append(s)
open("'$S'/held.ok","w").write("ok")
time.sleep(3600)' & H=$!
sleep 1
: > $S/force.tsv
for n in $(seq 1 $N); do
  if [ $((n%2)) -eq 0 ]; then order="before after"; else order="after before"; fi
  for arm in $order; do
    if (cd /tmp/rv-$arm && cargo test -p series-server --features lab-levers --quiet --lib -- --exact transport::server::tests::$T) > $S/out-$arm-$n.txt 2>&1; then v=green; else v=red; fi
    inuse=$(grep -c 'Address already in use' $S/out-$arm-$n.txt)
    printf '%s\t%s\t%s\t%s\n' $n $arm $v $inuse >> $S/force.tsv
  done
done
kill $H
cat $S/range.orig > /proc/sys/net/ipv4/ip_local_port_range
cut -f2,3 $S/force.tsv | sort | uniq -c
