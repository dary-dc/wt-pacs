#!/usr/bin/env bash
# The leg a network change cuts, held to a rate on the runner's loopback so a frame is seconds on the wire, and its bytes
# counted: docs/app/evidence/change-with-frame-on-wire.md §The fixture.
#   shape.sh on PORT KBIT     every IPv4 packet from PORT on lo through a token bucket
#   shape.sh bytes            bytes the bucket has sent since `on`, IP and transport headers included
#   shape.sh off
set -euo pipefail
case $1 in
  on)
    sudo modprobe sch_prio && sudo modprobe sch_tbf && sudo modprobe cls_u32
    sudo tc qdisc del dev lo root 2>/dev/null || true
    sudo tc qdisc add dev lo root handle 1: prio bands 4
    # burst above lo's 64 KiB segments, which a smaller bucket drops whole.
    sudo tc qdisc add dev lo parent 1:4 handle 40: tbf rate "${3}kbit" burst 256kb latency 2s
    sudo tc filter add dev lo parent 1: protocol ip prio 1 u32 match ip sport "$2" 0xffff flowid 1:4 ;;
  bytes) tc -s qdisc show dev lo | awk '/^qdisc tbf 40:/ {getline; print $2; exit}' ;;
  off) sudo tc qdisc del dev lo root 2>/dev/null || true ;;
esac
