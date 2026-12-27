find /etc/nginx /etc/wt-pacs /srv /var/lib/wt-pacs-reports /etc/letsencrypt /etc/ufw -printf '%p %y %m %U %s %l\n' 2>/dev/null | grep -v '^/etc/ufw/.*\.rules\.[0-9_]*' | sort
docker ps -a --format '{{.Names}} {{.Image}}' | sort
docker images --format '{{.Repository}}:{{.Tag}} {{.ID}}' | sort
ss -Hlntu | awk '{print $1, $5}' | grep -E ':(80|443|4433|87[0-9][0-9])$' | sort
ufw status verbose
nginx -T 2>/dev/null | sha256sum
