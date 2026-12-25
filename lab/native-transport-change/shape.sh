#!/usr/bin/env bash
# The server's ports on the runner's loopback, server to client, at 20 Mbit/s into a 250 000 B tail-drop queue
# (docs/transport/evidence/native-transport-arms.md §12.4); `shape.sh off` removes it. As root.
set -euo pipefail
tc qdisc del dev lo root 2> /dev/null || true
[[ "${1:-on}" == off ]] && exit 0
tc qdisc add dev lo root handle 1: htb default 10
tc class add dev lo parent 1: classid 1:10 htb rate 10gbit
tc class add dev lo parent 1: classid 1:20 htb rate 20mbit ceil 20mbit burst 70k cburst 70k
tc qdisc add dev lo parent 1:20 bfifo limit 250000
for port in 4433 4434 8443; do
  tc filter add dev lo parent 1: protocol ip prio 1 u32 match ip sport "$port" 0xffff flowid 1:20
done
tc class show dev lo
