set -euxo pipefail
COMMIT=2e57ee97ad179f126e2937a4f0ffd40624cda5ae NAME=viewer.test ADDR=127.0.0.1 LISTEN=443 SITES=/etc/nginx/conf.d FROM=/opt/series SERIES=us_cine_smoke NEW=d38be878bec8abc4a3deb817327e7824cc1a50d5
CHAIN=/etc/ssl/host/viewer.test.chain KEY=/etc/ssl/host/viewer.test.key CORES=--cpuset-cpus\ 2\,3
set -o pipefail
H2=""
v=$(nginx -v 2>&1 | sed -n 's#^nginx version: nginx/\([0-9.]*\).*#\1#p')
if nginx -V 2>&1 | grep -q -- --with-http_v2_module && [ "$(printf '1.25.1\n%s\n' "$v" | sort -V | head -n1)" = 1.25.1 ]; then H2="http2 on;"; fi
echo "nginx $v; HTTP/2 for this site: ${H2:-no}"

empty() { local out; out=$(eval "$1") || true; [ -z "$out" ] || { printf '%s\n^ should have been empty\n' "$out"; return 1; }; }

page() {
  docker pull -q "ghcr.io/dary-dc/wt-pacs-web:$1" &&
  docker create --name wt-pacs-page "ghcr.io/dary-dc/wt-pacs-web:$1" >/dev/null &&
  install -d "/srv/wt-pacs-pages/$1" &&
  docker cp wt-pacs-page:/srv/wt-pacs/. "/srv/wt-pacs-pages/$1/" &&
  rmdir "/srv/wt-pacs-pages/$1/wt" && ln -s /srv/wt-pacs-wt "/srv/wt-pacs-pages/$1/wt" &&
  docker run --rm --entrypoint sh -e SERIES="$SERIES" -e EXACT_SERIES= -e HTTP_LISTEN=127.0.0.1:8765 \
    -e TLS_LISTEN="listen $LISTEN ssl; $H2 ssl_certificate $CHAIN; ssl_certificate_key $KEY;" \
    -e WT_ORIGINS="https://$NAME:4433 wss://$NAME:4433" -e VISIT_REPORT= -e WEBSOCKET= "ghcr.io/dary-dc/wt-pacs-web:$1" \
    -c 'envsubst "\${SERIES} \${EXACT_SERIES} \${HTTP_LISTEN} \${TLS_LISTEN} \${WT_ORIGINS} \${VISIT_REPORT} \${WEBSOCKET}" < /etc/nginx/templates/wt-pacs.conf.template' |
    sed "s/server_name  _;/server_name $NAME;/" > "/etc/wt-pacs/site-$1.conf" &&
  docker rm wt-pacs-page >/dev/null && docker rmi "ghcr.io/dary-dc/wt-pacs-web:$1" >/dev/null
}

start() {
  docker run -d --name wt-pacs-server --restart unless-stopped --network host $CORES \
    --ulimit memlock=67108864 --ulimit nofile=65535 --security-opt seccomp=/etc/wt-pacs/seccomp-uring.json \
    -e EVERY_SERIES=1 -e SERIES="$SERIES" -e WT_URL="https://$NAME:4433/" \
    -v /srv/wt-pacs-studies:/studies:ro -v /srv/wt-pacs-wt:/run/wt-pacs -v /etc/wt-pacs/tls:/supplied:ro \
    --health-cmd "series-probe --addr $ADDR:4433 --cert-pem /certs/serving.pem" --health-interval 2s \
    "ghcr.io/dary-dc/wt-pacs-server:$1" --bind "$ADDR" --websocket
}

healthy() {
  for _ in $(seq 30); do
    [ "$(docker inspect -f '{{.State.Health.Status}}' wt-pacs-server)" = healthy ] && { echo healthy; return; }; sleep 2
  done
  docker logs --tail 20 wt-pacs-server; return 1
}

site() { install -m 0644 "/etc/wt-pacs/site-$1.conf" "$SITES/zz-wt-pacs.conf" && nginx -t && nginx -s reload && sleep 2; }

link() { ln -sfn "/srv/wt-pacs-pages/$1" /srv/wt-pacs.next && mv -T /srv/wt-pacs.next /srv/wt-pacs; }

check() {
  docker inspect -f '{{.Config.Image}}' wt-pacs-server | grep -Fx "ghcr.io/dary-dc/wt-pacs-server:$1" &&
  [ "$(readlink /srv/wt-pacs)" = "/srv/wt-pacs-pages/$1" ] &&
  curl -fsS "https://$NAME/wt/$SERIES/dev-transport.json" | grep -F "\"wt_url\": \"https://$NAME:4433/id/" | grep -F '"cert_sha256": ""' &&
  curl -fsS -o /dev/null -D - "https://$NAME/" | grep -i '^cross-origin-embedder-policy: require-corp'
}

echo install > /tmp/by-hand/phase
uname -m; docker version -f 'docker {{.Server.Version}}'; nproc; free -m | sed -n 2p
nginx -V 2>&1 | head -n1; nginx -V 2>&1 | grep -o -- --with-http_v2_module || echo "no HTTP/2 module"
nginx -T 2>/dev/null | grep -E '^\s*include |listen[^;]*\b443\b'
empty 'ss -Hlntu | grep -E ":(4433|8765)\s"'
empty 'docker ps -a --format "{{.Names}}" | grep -E "^wt-pacs-"'
empty 'ls -d /srv/wt-pacs /srv/wt-pacs-* /etc/wt-pacs 2>/dev/null'
empty 'nginx -T 2>/dev/null | grep -E "server_name[^;]*[[:space:]]$NAME[[:space:];]|\\\$(revalidate|visit_kept|visit_foreign|hsts)\b|zone=visit_report_|log_format +visit_report"'
openssl x509 -in "$CHAIN" -noout -subject -ext subjectAltName -enddate && test -r "$KEY"
ls -l "$FROM/$SERIES.sbnd" "$FROM/$SERIES.metadata.json"
curl -skv "https://$ADDR/" -o /dev/null 2>&1 | grep -E '^< HTTP|subject:' > /tmp/wt-pacs-default.before; cat /tmp/wt-pacs-default.before
install -d -m 0755 /etc/wt-pacs /srv/wt-pacs-studies /srv/wt-pacs-pages
install -d -o 10001 -m 0755 /srv/wt-pacs-wt
install -d -o 10001 -m 0700 /etc/wt-pacs/tls
install -m 0644 "$FROM"/*.sbnd "$FROM"/*.metadata.json /srv/wt-pacs-studies/
ls /srv/wt-pacs-studies
install -o 10001 -m 0644 "$CHAIN" /etc/wt-pacs/tls/cert.pem
install -o 10001 -m 0600 "$KEY" /etc/wt-pacs/tls/key.pem
cmp "$CHAIN" /etc/wt-pacs/tls/cert.pem && cmp "$KEY" /etc/wt-pacs/tls/key.pem && ls -l /etc/wt-pacs/tls
curl -fsSL "https://raw.githubusercontent.com/dary-dc/wt-pacs/$COMMIT/deploy/seccomp-uring.json" -o /etc/wt-pacs/seccomp-uring.json
grep -c io_uring_setup /etc/wt-pacs/seccomp-uring.json
docker pull -q "ghcr.io/dary-dc/wt-pacs-server:$COMMIT"
page "$COMMIT" && link "$COMMIT"
ls /srv/wt-pacs/client/viewer/index.html && readlink /srv/wt-pacs/wt && grep -n "server_name\|listen" "/etc/wt-pacs/site-$COMMIT.conf"
start "$COMMIT" && healthy
docker logs wt-pacs-server 2>&1 | grep -E '^(root|bind)='
docker inspect -f '{{.HostConfig.SecurityOpt}}' wt-pacs-server
docker inspect -f 'quota={{.HostConfig.NanoCpus}} pin={{.HostConfig.CpusetCpus}}' wt-pacs-server
grep Cpus_allowed_list "/proc/$(docker inspect -f '{{.State.Pid}}' wt-pacs-server)/status"
site "$COMMIT"
nginx -T 2>/dev/null | grep -E '^# configuration file .*zz-wt-pacs.conf'
curl -skv "https://$ADDR/" -o /dev/null 2>&1 | grep -E '^< HTTP|subject:' | diff /tmp/wt-pacs-default.before -
check "$COMMIT"

echo update > /tmp/by-hand/phase
docker pull -q "ghcr.io/dary-dc/wt-pacs-server:$NEW" && page "$NEW"
docker stop wt-pacs-server && docker rename wt-pacs-server wt-pacs-server-previous
start "$NEW" && healthy && link "$NEW"
cmp -s "/etc/wt-pacs/site-$NEW.conf" "$SITES/zz-wt-pacs.conf" || site "$NEW"
check "$NEW"

echo back > /tmp/by-hand/phase
docker rm -f wt-pacs-server && docker rename wt-pacs-server-previous wt-pacs-server && docker start wt-pacs-server && healthy
link "$COMMIT"
cmp -s "/etc/wt-pacs/site-$COMMIT.conf" "$SITES/zz-wt-pacs.conf" || site "$COMMIT"
check "$COMMIT"
rm -rf "/srv/wt-pacs-pages/$NEW" "/etc/wt-pacs/site-$NEW.conf"; docker rmi "ghcr.io/dary-dc/wt-pacs-server:$NEW"

echo update-again > /tmp/by-hand/phase
docker pull -q "ghcr.io/dary-dc/wt-pacs-server:$NEW" && page "$NEW"
docker stop wt-pacs-server && docker rename wt-pacs-server wt-pacs-server-previous
start "$NEW" && healthy && link "$NEW"
cmp -s "/etc/wt-pacs/site-$NEW.conf" "$SITES/zz-wt-pacs.conf" || site "$NEW"
check "$NEW"

echo keep > /tmp/by-hand/phase
docker rm wt-pacs-server-previous && docker rmi "ghcr.io/dary-dc/wt-pacs-server:$COMMIT"
rm -rf "/srv/wt-pacs-pages/$COMMIT" "/etc/wt-pacs/site-$COMMIT.conf"
COMMIT=$NEW

echo undo > /tmp/by-hand/phase
rm -f "$SITES/zz-wt-pacs.conf" && nginx -t && nginx -s reload
docker rm -f wt-pacs-server
rm -f /srv/wt-pacs; rm -rf /srv/wt-pacs-pages/* /etc/wt-pacs/site-*.conf
docker rmi "ghcr.io/dary-dc/wt-pacs-server:$COMMIT"
rm -f /etc/wt-pacs/seccomp-uring.json
rm -f /etc/wt-pacs/tls/cert.pem /etc/wt-pacs/tls/key.pem
find /srv/wt-pacs-studies -mindepth 1 -delete
rm -rf /etc/wt-pacs /srv/wt-pacs-studies /srv/wt-pacs-pages /srv/wt-pacs-wt
rm -f /tmp/wt-pacs-default.before

sleep 3
echo after > /tmp/by-hand/phase
