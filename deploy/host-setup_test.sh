#!/bin/sh
# deploy/host-setup.sh on a copy of the clone's deploy/, /etc in a temporary folder (ETC_DIR) and id, docker, ufw,
# iptables and chown stubbed: refused without root or compose; ufw's rules when ufw is active, else iptables' live and
# saved before the filter table's first rule, else nothing; certbot's pair copied with the README's modes, the renewal
# hook linked, deploy/.env written with its other lines kept; a second run changes nothing; WT_PORT=443's redirect of
# UDP 443 to the server's 4433 added in ufw's before.rules or iptables' nat table, live and saved, and taken out again.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/clone/deploy" "$T/bin" "$T/etc/letsencrypt/live/pacs.example"
cp "$ROOT/deploy/host-setup.sh" "$ROOT/deploy/renew.sh" "$T/clone/deploy/"
for tool in id docker ufw iptables chown; do
  printf '#!/bin/sh\necho "%s $*" >> %s/calls\n' "$tool" "$T" > "$T/bin/$tool"
done
cat >> "$T/bin/id" <<STUB
[ -e "$T/user" ] && echo 1000 || echo 0
STUB
cat >> "$T/bin/docker" <<STUB
[ ! -e "$T/no-compose" ]
STUB
# A reload loads before.rules' nat rules on top of the live ones, as ufw's \`iptables-restore -n\` does, never taking one out.
cat >> "$T/bin/ufw" <<STUB
[ "\$1" != status ] || cat "$T/ufw" 2>/dev/null
[ "\$1" != reload ] || [ ! -f "$T/etc/ufw/before.rules" ] || sed -n '/^\*nat/,/^COMMIT/s/^-A /nat /p' "$T/etc/ufw/before.rules" >> "$T/live"
STUB
# -C finds what -I put in; -D takes out one copy, as iptables does; a nat rule is kept as "nat <rule>".
cat >> "$T/bin/iptables" <<STUB
t=""; [ "\$1" != -t ] || { t="\$2 "; shift 2; }
case "\$1" in
  -C) shift; grep -qxF -- "\$t\$*" "$T/live" 2>/dev/null ;;
  -I) shift; echo "\$t\$*" >> "$T/live" ;;
  -D) shift; awk -v r="\$t\$*" '\$0 == r && !gone { gone = 1; next } { print }' "$T/live" > "$T/live.new"; mv "$T/live.new" "$T/live" ;;
esac
STUB
chmod +x "$T/bin/"*
failed=0
check() { if [ "$1" = "$2" ]; then echo "ok: $3"; else echo "FAIL: $3 (got '$1', want '$2')"; failed=1; fi; }
PORT="" ADDR=192.0.2.7
setup() { if WT_PORT="$PORT" ETC_DIR="$T/etc" PATH="$T/bin:$PATH" sh "$T/clone/deploy/host-setup.sh" pacs.example "$ADDR" s1 "$T/tls" \
  "$T/studies" < /dev/null > "$T/out" 2>&1; then echo 0; else echo $?; fi; }
fresh() { rm -rf "$T/calls" "$T/live" "$T/ufw" "$T/user" "$T/no-compose" "$T/tls" "$T/studies" "$T/etc/iptables" "$T/etc/ufw" \
  "$T/clone/deploy/.env" "$T/etc/letsencrypt/renewal-hooks"; touch "$T/calls"; PORT="" ADDR=192.0.2.7; }

fresh && touch "$T/user"
check "$(setup) $(ls "$T/clone/deploy/.env" "$T/tls" 2>/dev/null | wc -l)" "2 0" "not root: refused, nothing written"
fresh && touch "$T/no-compose"
check "$(setup) $(tail -n 1 "$T/out") $(ls "$T/tls" 2>/dev/null | wc -l)" "3 refused: docker and its compose plugin first 0" \
  "no compose: refused, nothing written"

fresh && echo 'Status: active' > "$T/ufw"
check "$(setup) $(grep -c '^ufw allow' "$T/calls") $(grep -v '^iptables -t nat -C' "$T/calls" | grep -c '^iptables' || true)" "0 4 0" \
  "ufw active: its four rules, iptables only asked for a live redirect"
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
  "SERVER_CPUS=4 DOMAIN=pacs.example PUBLISH_ADDR=192.0.2.7 WT_PORT=4433 WT_URL=https://pacs.example:4433/ WS_URL= TLS_DIR=$T/tls STUDIES=$T/studies SERIES=s1 EVERY_SERIES=1 " \
  "deploy/.env: its keys from the arguments, every other line kept"
DNAT='-A PREROUTING -d 192.0.2.7/32 -p udp -m udp --dport 443 -j DNAT --to-destination 192.0.2.7:4433'
nat_saved() { sed -n '/^\*nat/,/^COMMIT/p' "$T/etc/iptables/rules.v4" | tr '\n' '|'; }
fresh && mkdir "$T/etc/iptables" && printf '*nat\n:PREROUTING ACCEPT [0:0]\n-A PREROUTING -j OTHER\nCOMMIT\n*filter\nCOMMIT\n' > "$T/etc/iptables/rules.v4"
PORT=443
check "$(setup) $(nat_saved)" "0 *nat|:PREROUTING ACCEPT [0:0]|$DNAT|-A PREROUTING -j OTHER|COMMIT|" \
  "WT_PORT=443: UDP 443 sent to the server's 4433 on PUBLISH_ADDR, saved before the nat table's first rule"
check "$(grep '^nat ' "$T/live")" "nat ${DNAT#-A }" "and inserted live in the nat table"
check "$(grep -E '^W[TS]_(PORT|URL)=' "$T/clone/deploy/.env" | tr '\n' ' ')" "WT_PORT=443 WT_URL=https://pacs.example/ WS_URL=wss://pacs.example:4433/ " \
  "deploy/.env: the transport file names the page's own name and port 443, and the WebSocket the server's own TCP 4433"
PORT=""
check "$(setup) $(grep -c 'iptables -t nat -I' "$T/calls") $(grep -cxF -- "$DNAT" "$T/etc/iptables/rules.v4") $(grep -c '^WT_PORT=443$' "$T/clone/deploy/.env")" \
  "0 1 1 1" "a second run with no WT_PORT keeps deploy/.env's 443: nothing inserted or saved twice"
PORT=4433
check "$(setup) $(nat_saved) $(grep -c '^nat ' "$T/live" || true) $(grep -E '^W[TS]_URL=' "$T/clone/deploy/.env" | tr '\n' ' ')" \
  "0 *nat|:PREROUTING ACCEPT [0:0]|-A PREROUTING -j OTHER|COMMIT| 0 WT_URL=https://pacs.example:4433/ WS_URL= " \
  "WT_PORT=4433 again: the redirect taken out, saved and live, the transport back on 4433 and no ws_url"
fresh && mkdir "$T/etc/iptables" && printf '*filter\nCOMMIT\n' > "$T/etc/iptables/rules.v4" && PORT=443 ADDR=0.0.0.0
check "$(setup) $(nat_saved)" "0 *nat|:PREROUTING ACCEPT [0:0]|-A PREROUTING -p udp -m udp --dport 443 -j REDIRECT --to-ports 4433|COMMIT|" \
  "PUBLISH_ADDR 0.0.0.0: redirected to the receiving address; a saved file with no nat table gets one"
fresh && echo 'Status: active' > "$T/ufw" && mkdir -p "$T/etc/ufw" && printf '*filter\n-A ufw-before-input -i lo -j ACCEPT\nCOMMIT\n' > "$T/etc/ufw/before.rules"
PORT=443
check "$(setup) $(tr '\n' '|' < "$T/etc/ufw/before.rules") $(grep -c '^ufw reload' "$T/calls")" \
  "0 *filter|-A ufw-before-input -i lo -j ACCEPT|COMMIT|*nat|:PREROUTING ACCEPT [0:0]|$DNAT|COMMIT| 1" \
  "ufw active, WT_PORT=443: the redirect in before.rules' own nat table, ufw reloaded"
check "$(setup) $(grep -c '^ufw reload' "$T/calls") $(grep -cxF -- "$DNAT" "$T/etc/ufw/before.rules")" "0 1 1" \
  "a second run: before.rules unchanged, no second reload"
check "$(grep -cxF -- "nat ${DNAT#-A }" "$T/live")" 1 "ufw, WT_PORT=443: the redirect live once"
PATH="$T/bin:$PATH" ufw reload
check "$(grep -cxF -- "nat ${DNAT#-A }" "$T/live")" 2 "the owner's own ufw reload adds a second live copy (the stub, as ufw's iptables-restore -n)"
PORT=4433
check "$(setup) $(grep -c '^ufw reload' "$T/calls") $(grep -cxF -- "$DNAT" "$T/etc/ufw/before.rules" || true) $(grep -c '^nat ' "$T/live" || true)" \
  "0 3 0 0" "ufw, WT_PORT=4433 again: the redirect taken out of before.rules and every live copy, ufw reloaded"
fresh && PORT=8443
check "$(setup) $(tail -n 1 "$T/out") $(ls "$T/clone/deploy/.env" "$T/tls" 2>/dev/null | wc -l)" "2 refused: WT_PORT is 443 or 4433 0" \
  "another WT_PORT: refused, nothing written"
[ "$failed" = 0 ] && echo "all tests passed"
exit "$failed"
