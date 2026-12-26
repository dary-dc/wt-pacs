#!/usr/bin/env bash
# The port the emulator dials on the runner's loopback, server to client, at 20 Mbit/s into a 250 000 B tail-drop
# queue, as docs/transport/evidence/native-transport-arms.md §12.4 shapes it; `shape.sh off` removes it. As root.
set -euo pipefail
tc qdisc del dev lo root 2> /dev/null || true
[[ "${1:-on}" == off ]] && exit 0
tc qdisc add dev lo root handle 1: htb default 10
tc class add dev lo parent 1: classid 1:10 htb rate 10gbit
tc class add dev lo parent 1: classid 1:20 htb rate 20mbit ceil 20mbit burst 70k cburst 70k
tc qdisc add dev lo parent 1:20 bfifo limit 250000
tc filter add dev lo parent 1: protocol ip prio 1 u32 match ip sport 4434 0xffff flowid 1:20
