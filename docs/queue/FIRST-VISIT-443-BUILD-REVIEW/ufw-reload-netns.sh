set -e
f=$(mktemp); g=$(mktemp)
printf '*filter\n:INPUT ACCEPT [0:0]\nCOMMIT\n*nat\n:PREROUTING ACCEPT [0:0]\n-A PREROUTING -p udp -m udp --dport 443 -j REDIRECT --to-ports 4433\nCOMMIT\n' > $f
printf '*filter\n:INPUT ACCEPT [0:0]\nCOMMIT\n*nat\n:PREROUTING ACCEPT [0:0]\nCOMMIT\n' > $g
iptables-restore -n < $f; echo "after first start: $(iptables -t nat -S PREROUTING | grep -c 4433) redirect rule(s)"
iptables-restore -n < $f; echo "after a reload with the rule: $(iptables -t nat -S PREROUTING | grep -c 4433)"
iptables-restore -n < $g; echo "after a reload with it taken out of the file: $(iptables -t nat -S PREROUTING | grep -c 4433)"
