#!/usr/bin/env bash
# Reads, changes nothing; nothing that names a cloud (no hypervisor, DMI, CPU model, interface or driver): docs/design/lab-host.md §5.
set -euo pipefail
for key in net.ipv4.tcp_congestion_control net.core.rmem_max net.core.wmem_max net.core.rmem_default \
  net.core.wmem_default net.ipv4.udp_mem; do
  echo "$key=$(sysctl -n "$key")"
done
dev=$(ip -o route show default | awk '{ print $5; exit }')
ethtool -k "$dev" | grep -E '^[a-z-]*(segmentation|receive-offload|gro)[a-z-]*:'
echo "kernel=$(uname -r | cut -d- -f1)"
echo "nproc=$(nproc)"
grep '^MemTotal:' /proc/meminfo
