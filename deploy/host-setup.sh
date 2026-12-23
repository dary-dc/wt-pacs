#!/bin/sh
# host-setup.sh <domain> <address> <first series> [tls dir] [studies dir]: as root, once a host and safe to run again,
# what deploy/deploy.sh needs before its first run: deploy/README.md §From an empty host to the internet.
set -eu
usage="usage: deploy/host-setup.sh <domain> <address> <first series> [tls dir] [studies dir]"
domain=${1:?$usage} addr=${2:?$usage} first=${3:?$usage}
etc=${ETC_DIR:-/etc}    # a test lever: deploy/host-setup_test.sh
tls=${4:-$etc/wt-pacs/tls} studies=${5:-/srv/wt-pacs/studies}
[ "$(id -u)" = 0 ] || { echo "refused: run as root"; exit 2; }
docker compose version >/dev/null 2>&1 || { echo "refused: docker and its compose plugin first"; exit 3; }
cd "$(dirname "$(readlink -f "$0")")/.."

install -d -m 0755 "$tls" "$studies"
echo "folders: $tls, $studies"

# Port 80 for the certificate's challenge; why the host's firewall and not Docker's: README §Why each step.
tcp='-A INPUT -p tcp -m multiport --dports 80,443,4433 -j ACCEPT'
udp='-A INPUT -p udp -m udp --dport 4433 -j ACCEPT'
saved=$etc/iptables/rules.v4
if ufw status 2>/dev/null | grep -q '^Status: active'; then
  for rule in 80/tcp 443/tcp 4433/tcp 4433/udp; do ufw allow "$rule" >/dev/null; done
  echo "firewall: ufw allows TCP 80, 443 and 4433, UDP 4433"
elif [ -f "$saved" ]; then
  missing=""
  for rule in "$tcp" "$udp"; do
    # shellcheck disable=SC2086 # each rule is its words
    iptables -C ${rule#-A } 2>/dev/null || iptables -I ${rule#-A }
    grep -qxF -- "$rule" "$saved" || missing="$missing$rule
"
  done
  # Inserted before the filter table's first rule, as -I puts them live; iptables-persistent loads the file at boot.
  awk -v ours="${missing%?}" '/^\*filter/ { f = 1; seen = 1 }
    f && /^(-A |COMMIT)/ { if (ours != "") print ours; f = 0 }
    { print }
    END { if (!seen && ours != "") print "*filter\n" ours "\nCOMMIT" }' "$saved" > "$saved.new"
  mv "$saved.new" "$saved"
  echo "firewall: iptables accepts TCP 80, 443 and 4433, UDP 4433, saved in $saved"
else
  echo "firewall: no active ufw and no $saved: nothing changed; a firewall of another kind opens TCP 80, 443, 4433 and UDP 4433 by hand"
fi

live=$etc/letsencrypt/live/$domain
if [ -f "$live/fullchain.pem" ]; then
  install -m 0644 "$live/fullchain.pem" "$tls/cert.pem"
  install -m 0600 "$live/privkey.pem" "$tls/key.pem"
  chown 10001 "$tls/key.pem"
  echo "certificate: $live's pair in $tls"
else
  echo "certificate: none in $live yet: certbot certonly --standalone -d $domain, then this again"
fi
install -d "$etc/letsencrypt/renewal-hooks/deploy"
ln -sfn "$PWD/deploy/renew.sh" "$etc/letsencrypt/renewal-hooks/deploy/wt-pacs"
echo "renewal: certbot's deploy hook runs deploy/renew.sh"

# The servers' WebSocket asks for bbr, which a container without CAP_NET_ADMIN gets only if permitted: README §Why each step.
if modprobe tcp_bbr 2>/dev/null; then
  allowed=$(sysctl -n net.ipv4.tcp_allowed_congestion_control)
  case " $allowed " in *" bbr "*) ;; *) allowed="$allowed bbr" ;; esac
  sysctl -q -w net.ipv4.tcp_allowed_congestion_control="$allowed"
  install -d "$etc/modules-load.d" "$etc/sysctl.d"
  echo tcp_bbr > "$etc/modules-load.d/wt-pacs.conf"
  echo "net.ipv4.tcp_allowed_congestion_control = $allowed" > "$etc/sysctl.d/60-wt-pacs.conf"
  echo "tcp: bbr loaded and permitted ($allowed); no socket's default changed"
else
  echo "tcp: this kernel has no tcp_bbr: the WebSocket runs on the host's default, the banner's ws_congestion="
fi

keys='DOMAIN|PUBLISH_ADDR|WT_URL|TLS_DIR|STUDIES|SERIES|EVERY_SERIES'
{
  [ ! -f deploy/.env ] || grep -vE "^($keys)=" deploy/.env || true
  printf 'DOMAIN=%s\nPUBLISH_ADDR=%s\nWT_URL=https://%s:4433/\nTLS_DIR=%s\nSTUDIES=%s\nSERIES=%s\nEVERY_SERIES=1\n' \
    "$domain" "$addr" "$domain" "$tls" "$studies" "$first"
} > deploy/.env.new
mv deploy/.env.new deploy/.env
echo "deploy/.env: $(echo "$keys" | sed 's/|/, /g') written, its other lines kept"
echo "next: the series into $studies (README §Several series), then deploy/deploy.sh <commit>"
