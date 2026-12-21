#!/usr/bin/env bash
# Whether plain UDP leaves this runner (DNS to a public resolver), the kernel settings the transport relies on, and with
# LAB_HOST_URL the TCP round trip to the host, five connects. Prints no address: docs/design/net-client-actions.md §4.
set -uo pipefail
if [ -n "$(dig +short +time=3 +tries=1 @1.1.1.1 github.com A 2>/dev/null)" ]; then echo "udp53=ok"; else echo "udp53=failed"; fi
echo "kernel=$(uname -r) cc=$(sysctl -n net.ipv4.tcp_congestion_control) rmem_max=$(sysctl -n net.core.rmem_max) wmem_max=$(sysctl -n net.core.wmem_max)"
[ -n "${LAB_HOST_URL:-}" ] || exit 0
rtt=()
for _ in 1 2 3 4 5; do
  # Seconds from the name's answer to the connection's: one TCP handshake.
  rtt+=("$(curl -sk -o /dev/null --connect-timeout 5 -m 10 -w '%{time_namelookup} %{time_connect}' "$LAB_HOST_URL" | awk '{ if ($2 > 0) printf "%.1f", ($2 - $1) * 1000; else printf "-" }')")
done
echo "tcp_connect_ms=${rtt[*]}"
