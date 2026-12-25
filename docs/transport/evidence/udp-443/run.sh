#!/bin/sh
# run.sh: deploy/host-setup.sh's saved rules (WT_PORT=443, then 4433) loaded into a fresh network namespace, a datagram to
# UDP 443 sent in through a tun device; as root. The tools host-setup calls are stubbed, its rules.v4 is real.
set -eu
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)" HERE="$(cd "$(dirname "$0")" && pwd)"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/clone/deploy" "$T/bin" "$T/etc/iptables"
cp "$ROOT/deploy/host-setup.sh" "$ROOT/deploy/renew.sh" "$T/clone/deploy/"
for tool in docker ufw iptables chown; do printf '#!/bin/sh\n[ "$1" != status ]\n' > "$T/bin/$tool"; done
printf '#!/bin/sh\ncase " $* " in *" -C "*) exit 1 ;; esac\n' > "$T/bin/iptables"
printf '#!/bin/sh\necho 0\n' > "$T/bin/id"
chmod +x "$T/bin/"*
for case in "192.0.2.7 10.9.0.2 443" "0.0.0.0 0.0.0.0 443" "192.0.2.7 10.9.0.2 4433"; do
  set -- $case
  printf '*filter\n:INPUT ACCEPT [0:0]\nCOMMIT\n' > "$T/etc/iptables/rules.v4"
  WT_PORT=$3 ETC_DIR="$T/etc" PATH="$T/bin:$PATH" sh "$T/clone/deploy/host-setup.sh" pacs.example "$(echo "$1" | sed 's/192.0.2.7/10.9.0.2/')" s1 \
    "$T/tls" "$T/studies" > /dev/null
  echo "PUBLISH_ADDR $1 as 10.9.0.2, WT_PORT=$3: $(grep -c PREROUTING "$T/etc/iptables/rules.v4" || true) nat line(s) saved"
  unshare -n python3 -I "$HERE/redirect.py" "$T/etc/iptables/rules.v4" "$2" || echo "exit $?"
done
