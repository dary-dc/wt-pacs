#!/bin/sh
# [WT_PORT=443|4433] host-setup.sh <domain> <address> <first series> [tls dir] [studies dir]: as root, once a host and safe
# to run again, what deploy/deploy.sh needs before its first run: deploy/README.md §From an empty host to the internet.
set -eu
usage="usage: deploy/host-setup.sh <domain> <address> <first series> [tls dir] [studies dir]"
domain=${1:?$usage} addr=${2:?$usage} first=${3:?$usage}
etc=${ETC_DIR:-/etc}    # a test lever: deploy/host-setup_test.sh
tls=${4:-$etc/wt-pacs/tls} studies=${5:-/srv/wt-pacs/studies}
[ "$(id -u)" = 0 ] || { echo "refused: run as root"; exit 2; }
docker compose version >/dev/null 2>&1 || { echo "refused: docker and its compose plugin first"; exit 3; }
cd "$(dirname "$(readlink -f "$0")")/.."
wt_port=${WT_PORT:-$( [ ! -f deploy/.env ] || sed -n 's/^WT_PORT=//p' deploy/.env | tail -n 1)}
wt_port=${wt_port:-4433}
case $wt_port in 443 | 4433) ;; *) echo "refused: WT_PORT is 443 or 4433"; exit 2 ;; esac

install -d -m 0755 "$tls" "$studies"
echo "folders: $tls, $studies"

# Port 80 for the certificate's challenge; why the host's firewall and not Docker's: README §Why each step.
tcp='-A INPUT -p tcp -m multiport --dports 80,443,4433 -j ACCEPT'
udp='-A INPUT -p udp -m udp --dport 4433 -j ACCEPT'
# The host-network server keeps 4433; WT_PORT=443 sends the browser's UDP 443 to it: README §The transport on UDP 443.
if [ "$addr" = 0.0.0.0 ]; then nat='-A PREROUTING -p udp -m udp --dport 443 -j REDIRECT --to-ports 4433'
else nat="-A PREROUTING -d $addr/32 -p udp -m udp --dport 443 -j DNAT --to-destination $addr:4433"; fi
said=""; [ "$wt_port" = 4433 ] || said=", UDP 443 sent to 4433"
saved=$etc/iptables/rules.v4
# save <file> <table> <its chain line when new> <rules>: inserted before the table's first rule, as -I puts them live.
save() {
  awk -v table="*$2" -v chain="$3" -v ours="$4" '$0 == table { f = 1; seen = 1 }
    f && /^(-A |COMMIT)/ { if (ours != "") print ours; f = 0 }
    { print }
    END { if (!seen && ours != "") print table "\n" (chain == "" ? "" : chain "\n") ours "\nCOMMIT" }' "$1" > "$1.new"
  mv "$1.new" "$1"
}
# nat_rule <file>: the redirect added to the file's nat table when WT_PORT=443, else taken out of it.
nat_rule() {
  if [ "$wt_port" = 443 ]; then grep -qxF -- "$nat" "$1" || save "$1" nat ':PREROUTING ACCEPT [0:0]' "$nat"
  elif grep -qxF -- "$nat" "$1"; then grep -vxF -- "$nat" "$1" > "$1.new"; mv "$1.new" "$1"; fi
}
# nat_live: the redirect live once when WT_PORT=443, else no copy of it; each ufw reload adds one: README §The transport on UDP 443.
nat_live() {
  # shellcheck disable=SC2086 # the rule is its words
  if [ "$wt_port" = 443 ]; then iptables -t nat -C ${nat#-A } 2>/dev/null || iptables -t nat -I ${nat#-A }
  else while iptables -t nat -C ${nat#-A } 2>/dev/null; do iptables -t nat -D ${nat#-A } || break; done; fi
}
if ufw status 2>/dev/null | grep -q '^Status: active'; then
  for rule in 80/tcp 443/tcp 4433/tcp 4433/udp; do ufw allow "$rule" >/dev/null; done
  rules=$etc/ufw/before.rules
  cp "$rules" "$rules.was" && nat_rule "$rules"
  cmp -s "$rules" "$rules.was" || ufw reload >/dev/null
  rm -f "$rules.was"
  nat_live
  echo "firewall: ufw allows TCP 80, 443 and 4433, UDP 4433$said"
elif [ -f "$saved" ]; then
  missing=""
  for rule in "$tcp" "$udp"; do
    # shellcheck disable=SC2086 # each rule is its words
    iptables -C ${rule#-A } 2>/dev/null || iptables -I ${rule#-A }
    grep -qxF -- "$rule" "$saved" || missing="$missing$rule
"
  done
  save "$saved" filter "" "${missing%?}"
  nat_live
  nat_rule "$saved"
  echo "firewall: iptables accepts TCP 80, 443 and 4433, UDP 4433$said, saved in $saved"
else
  echo "firewall: no active ufw and no $saved: nothing changed; a firewall of another kind opens TCP 80, 443, 4433 and UDP 4433$said by hand"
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

keys='DOMAIN|PUBLISH_ADDR|WT_PORT|WT_URL|WS_URL|TLS_DIR|STUDIES|SERIES|EVERY_SERIES'
port=":$wt_port" ws=""; [ "$wt_port" != 443 ] || port="" ws="wss://$domain:4433/"
{
  [ ! -f deploy/.env ] || grep -vE "^($keys)=" deploy/.env || true
  printf 'DOMAIN=%s\nPUBLISH_ADDR=%s\nWT_PORT=%s\nWT_URL=https://%s%s/\nWS_URL=%s\nTLS_DIR=%s\nSTUDIES=%s\nSERIES=%s\nEVERY_SERIES=1\n' \
    "$domain" "$addr" "$wt_port" "$domain" "$port" "$ws" "$tls" "$studies" "$first"
} > deploy/.env.new
mv deploy/.env.new deploy/.env
echo "deploy/.env: $(echo "$keys" | sed 's/|/, /g') written, its other lines kept"
echo "next: the series into $studies (README §Several series), then deploy/deploy.sh <commit>"
