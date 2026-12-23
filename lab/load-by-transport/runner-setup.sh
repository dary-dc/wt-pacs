#!/usr/bin/env bash
# A GitHub ubuntu-24.04 runner made ready for the run: bbr, unprivileged user namespaces, the kernel link's modules,
# strace, nginx (page §A5), and the versions. load-by-transport.md §5.
set -euo pipefail
sudo modprobe tcp_bbr
sudo sysctl -q -w kernel.apparmor_restrict_unprivileged_userns=0
mods=(sch_netem sch_tbf act_police cls_matchall bridge veth)
sudo modprobe -a "${mods[@]}" 2>/dev/null || {
  sudo apt-get install -y -q "linux-modules-extra-$(uname -r)" >/dev/null
  sudo modprobe -a "${mods[@]}"
}
command -v strace >/dev/null || sudo apt-get install -y -q strace >/dev/null
command -v nginx >/dev/null || sudo apt-get install -y -q nginx >/dev/null
uname -r; nproc; free -g | sed -n 2p; node --version; openssl version
nginx -v
echo "chrome: $(readlink -f "$(command -v google-chrome)") $(google-chrome --version)"
