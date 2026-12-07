#!/usr/bin/env bash
# Whether plain UDP leaves this runner (DNS to a public resolver), and the kernel settings the transport relies on. Prints no address.
set -uo pipefail
if [ -n "$(dig +short +time=3 +tries=1 @1.1.1.1 github.com A 2>/dev/null)" ]; then echo "udp53=ok"; else echo "udp53=failed"; fi
echo "kernel=$(uname -r) cc=$(sysctl -n net.ipv4.tcp_congestion_control) rmem_max=$(sysctl -n net.core.rmem_max) wmem_max=$(sysctl -n net.core.wmem_max)"
