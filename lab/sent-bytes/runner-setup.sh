#!/usr/bin/env bash
# The kernel link's modules on a runner (sent-bytes.md §5), from the kernel's extra modules when the image lacks them.
set -euo pipefail
mods=(sch_netem sch_tbf bridge veth)
sudo modprobe -a "${mods[@]}" 2>/dev/null || {
  sudo apt-get install -y -q "linux-modules-extra-$(uname -r)" >/dev/null
  sudo modprobe -a "${mods[@]}"
}
uname -r
