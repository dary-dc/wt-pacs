#!/bin/sh
# B1 of SEVERAL-SERIES-REVIEW: under EVERY_SERIES the default transport file is written 0600, so an nginx worker
# running as another user answers 403 for /wt/dev-transport.json. Run as root from a checkout of claude/several-series,
# with nginx on PATH (/usr/sbin on Debian and Ubuntu):   sh b1.sh
set -eu
D=$(mktemp -d /srv/b1.XXXXXX) && T=$(mktemp -d)
trap 'nginx -c "$D/nginx.conf" -s stop 2>/dev/null; rm -rf "$D" "$T"' EXIT
mkdir -p "$D/wt" "$D/tmp" "$T/certs" "$T/bin" "$T/studies"
for id in a1 b2; do echo B >"$T/studies/$id.sbnd"; echo '{}' >"$T/studies/$id.metadata.json"; done
sed -e "s#/certs/#$T/certs/#g" -e "s#/run/wt-pacs/#$D/wt/#g" -e "s# /studies # $T/studies #" deploy/server-start.sh >"$T/start.sh"
printf '#!/bin/sh\necho "$@"\n' >"$T/bin/series-server" && chmod +x "$T/bin/series-server" && cp scripts/series-root.sh "$T/bin/"
PATH="$T/bin:$PATH" EVERY_SERIES=1 SERIES=b2 sh "$T/start.sh" >/dev/null
chown -R 10001:10001 "$D/wt" && chmod 0755 "$D" "$D/wt"
stat -c '%a %n' "$D/wt/dev-transport.json" "$D/wt/b2/dev-transport.json"
cat >"$D/nginx.conf" <<CONF
user nobody nogroup;
pid $D/nginx.pid; error_log $D/error.log; daemon on;
events {}
http { access_log off;
 client_body_temp_path $D/tmp; proxy_temp_path $D/tmp; fastcgi_temp_path $D/tmp; uwsgi_temp_path $D/tmp; scgi_temp_path $D/tmp;
 server { listen 127.0.0.1:18765;
  location = /wt/dev-transport.json { alias $D/wt/dev-transport.json; default_type application/json; }
  location ~ ^/wt/([A-Za-z0-9_-]+)/dev-transport\.json\$ { alias $D/wt/\$1/dev-transport.json; default_type application/json; }
 } }
CONF
nginx -c "$D/nginx.conf"
for p in /wt/dev-transport.json /wt/b2/dev-transport.json; do echo "$p $(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:18765$p")"; done
chmod 0644 "$D/wt/dev-transport.json"
echo "/wt/dev-transport.json after chmod 0644: $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:18765/wt/dev-transport.json)"
