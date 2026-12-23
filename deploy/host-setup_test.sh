#!/bin/sh
# deploy/host-setup.sh on a copy of the clone's deploy/, /etc in a temporary folder (ETC_DIR) and id, docker, ufw,
# iptables and chown stubbed: refused without root or compose; ufw's rules when ufw is active, else iptables' live and
# saved before the filter table's first rule, else nothing; certbot's pair copied with the README's modes, the renewal
# hook linked, deploy/.env written with its other lines kept; bbr loaded and added to the permitted controllers, kept
# across a reboot, once; a kernel without it: nothing changed, said; a second run changes nothing.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/clone/deploy" "$T/bin" "$T/etc/letsencrypt/live/pacs.example"
cp "$ROOT/deploy/host-setup.sh" "$ROOT/deploy/renew.sh" "$T/clone/deploy/"
for tool in id docker ufw iptables chown modprobe sysctl; do
  printf '#!/bin/sh\necho "%s $*" >> %s/calls\n' "$tool" "$T" > "$T/bin/$tool"
done
cat >> "$T/bin/id" <<STUB
[ -e "$T/user" ] && echo 1000 || echo 0
STUB
cat >> "$T/bin/docker" <<STUB
[ ! -e "$T/no-compose" ]
STUB
cat >> "$T/bin/ufw" <<STUB
[ "\$1" != status ] || cat "$T/ufw" 2>/dev/null
STUB
# -C finds what -I put in.
cat >> "$T/bin/iptables" <<STUB
case "\$1" in -C) shift; grep -qxF -- "\$*" "$T/live" 2>/dev/null ;; -I) shift; echo "\$*" >> "$T/live" ;; esac
STUB
cat >> "$T/bin/modprobe" <<STUB
[ ! -e "$T/no-bbr" ]
STUB
# The permitted list lives in $T/allowed; -w writes it.
cat >> "$T/bin/sysctl" <<STUB
case "\$1" in -n) cat "$T/allowed" ;; -q) echo "\${3#*=}" > "$T/allowed" ;; esac
STUB
chmod +x "$T/bin/"*
failed=0
check() { if [ "$1" = "$2" ]; then echo "ok: $3"; else echo "FAIL: $3 (got '$1', want '$2')"; failed=1; fi; }
setup() { if ETC_DIR="$T/etc" PATH="$T/bin:$PATH" sh "$T/clone/deploy/host-setup.sh" pacs.example 192.0.2.7 s1 "$T/tls" "$T/studies" \
  < /dev/null > "$T/out" 2>&1; then echo 0; else echo $?; fi; }
fresh() { rm -rf "$T/calls" "$T/live" "$T/ufw" "$T/user" "$T/no-compose" "$T/tls" "$T/studies" "$T/etc/iptables" \
  "$T/clone/deploy/.env" "$T/etc/letsencrypt/renewal-hooks" "$T/no-bbr" "$T/etc/modules-load.d" "$T/etc/sysctl.d"; touch "$T/calls"
  echo "reno cubic" > "$T/allowed"; }

fresh && touch "$T/user"
check "$(setup) $(ls "$T/clone/deploy/.env" "$T/tls" 2>/dev/null | wc -l)" "2 0" "not root: refused, nothing written"
fresh && touch "$T/no-compose"
check "$(setup) $(tail -n 1 "$T/out") $(ls "$T/tls" 2>/dev/null | wc -l)" "3 refused: docker and its compose plugin first 0" \
  "no compose: refused, nothing written"

fresh && echo 'Status: active' > "$T/ufw"
check "$(setup) $(grep -c '^ufw allow' "$T/calls") $(grep -c '^iptables' "$T/calls" || true)" "0 4 0" "ufw active: its four rules, no iptables"
check "$(grep '^ufw allow' "$T/calls" | tr '\n' ' ')" "ufw allow 80/tcp ufw allow 443/tcp ufw allow 4433/tcp ufw allow 4433/udp " \
  "TCP 80 (the challenge), 443 and 4433, UDP 4433"

fresh && echo "Status: inactive" > "$T/ufw" && mkdir "$T/etc/iptables" && printf '*nat\n:PREROUTING ACCEPT [0:0]\nCOMMIT\n*filter\n:INPUT DROP [0:0]\n-A INPUT -i lo -j ACCEPT\n-A INPUT -j DROP\nCOMMIT\n' > "$T/etc/iptables/rules.v4"
check "$(setup) $(sed -n '/^\*filter/,/^COMMIT/p' "$T/etc/iptables/rules.v4" | grep -- '^-A INPUT' | tr '\n' '|')" \
  "0 -A INPUT -p tcp -m multiport --dports 80,443,4433 -j ACCEPT|-A INPUT -p udp -m udp --dport 4433 -j ACCEPT|-A INPUT -i lo -j ACCEPT|-A INPUT -j DROP|" \
  "ufw inactive, iptables-persistent's file: both rules saved before the filter table's first rule"
check "$(head -n 3 "$T/etc/iptables/rules.v4" | tr '\n' ' ')" "*nat :PREROUTING ACCEPT [0:0] COMMIT " "the other tables kept"
check "$(cat "$T/live" | tr '\n' ' ')" "INPUT -p tcp -m multiport --dports 80,443,4433 -j ACCEPT INPUT -p udp -m udp --dport 4433 -j ACCEPT " \
  "and inserted live"
cp "$T/etc/iptables/rules.v4" "$T/saved-once" && cp "$T/clone/deploy/.env" "$T/env-once"
check "$(setup) $(grep -c 'iptables -I' "$T/calls") $(cmp -s "$T/saved-once" "$T/etc/iptables/rules.v4" && echo same) $(cmp -s "$T/env-once" "$T/clone/deploy/.env" && echo same)" \
  "0 2 same same" "a second run: no rule inserted or saved twice, deploy/.env the same"
fresh && mkdir "$T/etc/iptables" && : > "$T/etc/iptables/rules.v4"
check "$(setup) $(tr '\n' ' ' < "$T/etc/iptables/rules.v4")" \
  "0 *filter -A INPUT -p tcp -m multiport --dports 80,443,4433 -j ACCEPT -A INPUT -p udp -m udp --dport 4433 -j ACCEPT COMMIT " \
  "a saved file with no filter table gets one holding the two rules"

fresh
check "$(setup) $(grep -cE '^(ufw allow|iptables)' "$T/calls" || true) $(grep -c '^firewall: no active ufw' "$T/out")" "0 0 1" \
  "neither ufw active nor iptables-persistent: nothing changed, said"
check "$(grep '^certificate' "$T/out")" \
  "certificate: none in $T/etc/letsencrypt/live/pacs.example yet: certbot certonly --standalone -d pacs.example, then this again" \
  "no certificate yet: the certbot step named"
check "$(stat -c %a "$T/tls") $(stat -c %a "$T/studies")" "755 755" "the certificate and series folders"
check "$(readlink -f "$T/etc/letsencrypt/renewal-hooks/deploy/wt-pacs")" "$T/clone/deploy/renew.sh" "certbot's deploy hook is the clone's renew.sh"

fresh && echo CHAIN > "$T/etc/letsencrypt/live/pacs.example/fullchain.pem" && echo KEY > "$T/etc/letsencrypt/live/pacs.example/privkey.pem"
printf 'SERIES=old\nSERVER_CPUS=4\nDOMAIN=old.example\n' > "$T/clone/deploy/.env"
check "$(setup) $(cat "$T/tls/cert.pem") $(cat "$T/tls/key.pem") $(stat -c %a "$T/tls/cert.pem") $(stat -c %a "$T/tls/key.pem") $(grep -c '^chown 10001 .*/tls/key.pem$' "$T/calls")" \
  "0 CHAIN KEY 644 600 1" "certbot's pair in TLS_DIR, the key the server's user's alone"
check "$(tr '\n' ' ' < "$T/clone/deploy/.env")" \
  "SERVER_CPUS=4 DOMAIN=pacs.example PUBLISH_ADDR=192.0.2.7 WT_URL=https://pacs.example:4433/ TLS_DIR=$T/tls STUDIES=$T/studies SERIES=s1 EVERY_SERIES=1 " \
  "deploy/.env: its keys from the arguments, every other line kept"
fresh
check "$(setup) $(cat "$T/allowed") $(grep -c 'tcp_congestion_control' "$T/calls") $(cat "$T/etc/modules-load.d/wt-pacs.conf") $(cat "$T/etc/sysctl.d/60-wt-pacs.conf")" \
  "0 reno cubic bbr 0 tcp_bbr net.ipv4.tcp_allowed_congestion_control = reno cubic bbr" \
  "bbr loaded and appended to the permitted controllers, live and across a reboot; the default untouched"
check "$(setup) $(cat "$T/allowed") $(cat "$T/etc/sysctl.d/60-wt-pacs.conf")" \
  "0 reno cubic bbr net.ipv4.tcp_allowed_congestion_control = reno cubic bbr" "a second run: bbr not added twice"
fresh && touch "$T/no-bbr"
check "$(setup) $(cat "$T/allowed") $(ls "$T/etc/sysctl.d" "$T/etc/modules-load.d" 2>/dev/null | wc -l) $(grep -c '^tcp: this kernel has no tcp_bbr' "$T/out")" \
  "0 reno cubic 0 1" "a kernel without tcp_bbr: nothing changed, said"
[ "$failed" = 0 ] && echo "all tests passed"
exit "$failed"
