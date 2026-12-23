#!/usr/bin/env bash
# The CI cell's link, as root: two namespaces on a veth, the host's egress profile or the bare policer on the server's
# side. lab/policer-bundles/rule.md §Links
#
#   link.sh up | set HOST|BUNDLE|WIRE | clear | counters | down        PROFILE=<the host's egress-profile>
set -euo pipefail
PROFILE=${PROFILE:-/usr/local/sbin/wt-pacs-egress-profile}
srv() { ip netns exec srv "$@"; }

case $1 in
  up)
    ip netns add srv
    ip netns add cli
    ip link add vs netns srv type veth peer name vc netns cli
    srv ip addr add 10.77.0.1/24 dev vs
    ip netns exec cli ip addr add 10.77.0.2/24 dev vc
    for ns in srv cli; do ip netns exec $ns ip link set lo up; done
    srv ip link set vs up
    ip netns exec cli ip link set vc up
    # egress-profile finds its device by the default route.
    srv ip route add default via 10.77.0.2
    # The round trip, on the client's side so the server's egress is the profile alone.
    ip netns exec cli tc qdisc add dev vc root netem delay 120ms limit 100000
    srv sysctl -q -w net.ipv4.tcp_congestion_control=cubic net.ipv4.tcp_no_metrics_save=1 \
      net.ipv4.tcp_wmem="4096 16384 4194304"
    ip netns exec cli sysctl -q -w net.ipv4.tcp_rmem="4096 131072 33554432"
    ;;
  set)
    case $2 in
      HOST) srv "$PROFILE" apply policer-10 900 ;;
      BUNDLE) srv tc qdisc replace dev vs root handle 7a73: tbf rate 10mbit burst 32kb limit 3kb ;;
      # A policer as a wire has one: each datagram passed or dropped on arrival by the same bucket, no queue. The server's
      # veth segments before it sends, so the police sees datagrams, not bundles: rule.md §2026-12-23, the fix.
      WIRE)
        srv ethtool -K vs tx-udp-segmentation off tso off gso off
        ip netns exec cli tc qdisc add dev vc ingress
        ip netns exec cli tc filter add dev vc parent ffff: matchall action police rate 10mbit burst 32kb mtu 64kb conform-exceed drop
        ;;
      *) echo "no link '$2'" >&2; exit 2 ;;
    esac
    ;;
  clear)
    srv "$PROFILE" clear
    srv tc qdisc del dev vs root 2>/dev/null || true
    ip netns exec cli tc qdisc del dev vc ingress 2>/dev/null || true
    srv ethtool -K vs tx-udp-segmentation on tso on gso on
    ;;
  counters)
    srv tc -s -j qdisc show dev vs
    ip netns exec cli tc -s filter show dev vc parent ffff: 2>/dev/null || true
    ;;
  down) ip netns del srv; ip netns del cli ;;
  *) echo "usage: link.sh up | set LINK | clear | counters | down" >&2; exit 2 ;;
esac
