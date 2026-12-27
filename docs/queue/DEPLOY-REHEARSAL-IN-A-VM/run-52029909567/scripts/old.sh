set -euxo pipefail
PS4='+ ${EPOCHREALTIME} '
COMMIT=f893d77432e439190d79b935c7c9e20d022d752a NAME=viewer.test ADDR=10.0.2.15 LISTEN=443 SITES=/etc/nginx/sites-enabled FROM=/root/r/series SERIES=us_cine_smoke NEW=1a5f523243b4f87f1013ac2853f1e0a3dcb445a9 INNER=8765
CHAIN=/etc/ssl/host/viewer.test.chain KEY=/etc/ssl/host/viewer.test.key CORES="--cpus 2" VISIT_REPORTS=1 SERVER_FLAGS="" R=/root/r
set -o pipefail
H2=""
v=$(nginx -v 2>&1 | sed -n 's#^nginx version: nginx/\([0-9.]*\).*#\1#p')
if nginx -V 2>&1 | grep -q -- --with-http_v2_module && [ "$(printf '1.25.1\n%s\n' "$v" | sort -V | head -n1)" = 1.25.1 ]; then H2="http2 on;"; fi
echo "nginx $v; HTTP/2 for this site: ${H2:-no}"

empty() { local out; out=$(eval "$1") || true; [ -z "$out" ] || { printf '%s\n^ should have been empty\n' "$out"; return 1; }; }

page() {
  case "$VISIT_REPORTS" in 0|1) ;; *) echo "VISIT_REPORTS \"$VISIT_REPORTS\" is neither 0 nor 1" >&2; return 1 ;; esac &&
  docker pull -q "ghcr.io/dary-dc/wt-pacs-web:$1" &&
  docker create --name wt-pacs-page "ghcr.io/dary-dc/wt-pacs-web:$1" >/dev/null &&
  install -d "/srv/wt-pacs-pages/$1" &&
  docker cp wt-pacs-page:/srv/wt-pacs/. "/srv/wt-pacs-pages/$1/" &&
  rmdir "/srv/wt-pacs-pages/$1/wt" && ln -s /srv/wt-pacs-wt "/srv/wt-pacs-pages/$1/wt" &&
  docker run --rm --entrypoint sh -e SERIES="$SERIES" -e EXACT_SERIES= -e HTTP_LISTEN="127.0.0.1:$INNER" \
    -e TLS_LISTEN="listen $LISTEN ssl; $H2 ssl_certificate $CHAIN; ssl_certificate_key $KEY;" \
    -e WT_ORIGINS="https://$NAME:4433 wss://$NAME:4433" -e VISIT_REPORTS="$VISIT_REPORTS" -e INNER="$INNER" -e WEBSOCKET= \
    "ghcr.io/dary-dc/wt-pacs-web:$1" -c 'VISIT_REPORT=$([ "$VISIT_REPORTS" = 1 ] && sed -e "s#/reports/#/var/lib/wt-pacs-reports/#" \
      -e "s#127.0.0.1:8765/#127.0.0.1:$INNER/#" /etc/nginx/templates/visit-report.conf) envsubst "\${SERIES} \${EXACT_SERIES} \${HTTP_LISTEN} \${TLS_LISTEN} \${WT_ORIGINS} \${VISIT_REPORT} \${WEBSOCKET}" < /etc/nginx/templates/wt-pacs.conf.template' |
    sed -e "s/server_name  _;/server_name $NAME;/" -e "s#alias /studies/#alias /srv/wt-pacs-studies/#" > "/etc/wt-pacs/site-$1.conf" &&
  docker rm wt-pacs-page >/dev/null && docker rmi "ghcr.io/dary-dc/wt-pacs-web:$1" >/dev/null
}

start() {
  docker run -d --name wt-pacs-server --restart unless-stopped --network host $CORES \
    --ulimit memlock=67108864 --ulimit nofile=65535 --security-opt seccomp=/etc/wt-pacs/seccomp-uring.json \
    -e EVERY_SERIES=1 -e SERIES="$SERIES" -e WT_URL="https://$NAME:4433/" \
    -v /srv/wt-pacs-studies:/studies:ro -v /srv/wt-pacs-wt:/run/wt-pacs -v /etc/wt-pacs/tls:/supplied:ro \
    --health-cmd "series-probe --addr $ADDR:4433 --cert-pem /certs/serving.pem" --health-interval 2s --health-timeout 2s --health-retries 15 \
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
  docker inspect -f '{{.State.Running}} {{.Config.Image}}' wt-pacs-server | grep -Fx "true ghcr.io/dary-dc/wt-pacs-server:$1" &&
  [ "$(readlink /srv/wt-pacs)" = "/srv/wt-pacs-pages/$1" ] &&
  curl -fsS "https://$NAME/wt/$SERIES/dev-transport.json" | grep -F "\"wt_url\": \"https://$NAME:4433/id/" | grep -F '"cert_sha256": ""' &&
  curl -fsS -o /dev/null -D - "https://$NAME/" | grep -i '^cross-origin-embedder-policy: require-corp' &&
  curl -fsS "https://$NAME/series/metadata" | cmp - "/srv/wt-pacs-studies/$SERIES.metadata.json" &&
  curl -sS -o /dev/null -w '%{http_code}\n' "https://$NAME/visit-report" | grep -x "$([ "$VISIT_REPORTS" = 1 ] && echo 204 || echo 404)"
}

# A renewal as certbot makes one: a new leaf where CHAIN and KEY are, then the hook for CHAIN's lineage.
renew() {
  (cd "$R/ca" &&
    openssl req -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -subj /CN=viewer.test -keyout renewed.key -out renewed.csr 2>/dev/null &&
    openssl x509 -req -in renewed.csr -CA ca.pem -CAkey ca.key -CAcreateserial -days 2 -extfile ext.viewer -out renewed.crt 2>/dev/null &&
    cat renewed.crt ca.pem > "$CHAIN" && install -m 0600 renewed.key "$KEY")
  RENEWED_LINEAGE="$(dirname "$CHAIN")" /etc/letsencrypt/renewal-hooks/deploy/wt-pacs && healthy
}
# A team's report and an automated one, to $1, each answered $2.
send() {
  for from in team automated; do
    curl -sS -o /dev/null -w '%{http_code}\n' -H "Origin: https://$NAME" --data "{\"schema\":4,\"from\":\"$from\",\"visit\":\"rehearsal\"}" "$1" | grep -x "$2"
  done
}
# The reports kept: $1 lines in the server's day files, $2 in the visits.log nginx kept before the server did; none automated.
kept() {
  local day log
  for _ in $(seq 10); do
    day=$({ cat /var/lib/wt-pacs-reports/visits-*.log 2>/dev/null || :; } | wc -l); log=$({ cat /var/lib/wt-pacs-reports/visits.log 2>/dev/null || :; } | wc -l)
    [ "$day $log" = "$1 $2" ] && break; sleep 0.5
  done
  ls -ln /var/lib/wt-pacs-reports; stat -c '%u %a' /var/lib/wt-pacs-reports
  [ "$day $log" = "$1 $2" ] || { echo "FINDING kept: day files $day, visits.log $log; wanted $1, $2"; return 1; }
  if grep -q automated /var/lib/wt-pacs-reports/visits*.log 2>/dev/null; then echo "FINDING an automated visit kept"; return 1; fi
}
# What is running after a boot, before any command touches it.
came_back() {
  cat /proc/sys/kernel/random/boot_id; uptime -s
  for u in nginx docker ufw; do echo "$u $(systemctl is-enabled $u) $(systemctl is-active $u)"; done
  ufw status | head -n1
  docker ps -a --format '{{.Names}} {{.Image}} {{.Status}}'
  docker inspect -f '{{.Name}} restarts={{.RestartCount}} started={{.State.StartedAt}}' wt-pacs-server
  ls -l /srv/wt-pacs /srv/wt-pacs-wt
}
uname -m; docker version -f 'docker {{.Server.Version}}'; nproc; free -m | sed -n 2p
nginx -V 2>&1 | head -n1; nginx -V 2>&1 | grep -o -- --with-http_v2_module || echo "no HTTP/2 module"
nginx -T 2>/dev/null | grep -E '^\s*include |listen[^;]*\b443\b'
empty 'ss -Hlntu | grep -E ":(4433|$INNER)\s"'
empty 'docker ps -a --format "{{.Names}}" | grep -E "^wt-pacs-"'
empty 'ls -d /srv/wt-pacs /srv/wt-pacs-* /etc/wt-pacs /var/lib/wt-pacs-reports /etc/letsencrypt/renewal-hooks/deploy/wt-pacs 2>/dev/null'
empty 'nginx -T 2>/dev/null | grep -E "server_name[^;]*[[:space:]]$NAME[[:space:];]|\\\$(revalidate|visit_kept|visit_foreign|hsts)\b|zone=visit_report_|log_format +visit_report"'
openssl x509 -in "$CHAIN" -noout -subject -ext subjectAltName -enddate
test -r "$KEY"
ls -l "$FROM/$SERIES.sbnd" "$FROM/$SERIES.metadata.json"
curl -skv "https://$ADDR/" -o /dev/null 2>&1 | grep -E '^< HTTP|subject:' > /tmp/wt-pacs-default.before; cat /tmp/wt-pacs-default.before
install -d -m 0755 /etc/wt-pacs /srv/wt-pacs-studies /srv/wt-pacs-pages
install -d -o 10001 -m 0755 /srv/wt-pacs-wt
install -d -o 10001 -m 0700 /etc/wt-pacs/tls
WORKER=$(nginx -T 2>/dev/null | awk '$1 == "user" && !u { sub(";", "", $2); u = $2 } END { print u }')
: "${WORKER:=$(nginx -V 2>&1 | grep -o -- '--user=[^ ]*' | cut -d= -f2)}"
id "${WORKER:=nobody}"
install -d -o "$WORKER" -m 0700 /var/lib/wt-pacs-reports
install -m 0644 "$FROM"/*.sbnd "$FROM"/*.metadata.json /srv/wt-pacs-studies/
ls /srv/wt-pacs-studies
install -o 10001 -m 0644 "$CHAIN" /etc/wt-pacs/tls/cert.pem
install -o 10001 -m 0600 "$KEY" /etc/wt-pacs/tls/key.pem
cmp "$CHAIN" /etc/wt-pacs/tls/cert.pem
cmp "$KEY" /etc/wt-pacs/tls/key.pem
ls -l /etc/wt-pacs/tls
curl -fsSL "https://raw.githubusercontent.com/dary-dc/wt-pacs/$COMMIT/deploy/seccomp-uring.json" -o /etc/wt-pacs/seccomp-uring.json
grep -c io_uring_setup /etc/wt-pacs/seccomp-uring.json
docker pull -q "ghcr.io/dary-dc/wt-pacs-server:$COMMIT"
page "$COMMIT" && link "$COMMIT"
ls /srv/wt-pacs/client/viewer/index.html
readlink /srv/wt-pacs/wt
grep -n "server_name\|listen" "/etc/wt-pacs/site-$COMMIT.conf"
start "$COMMIT" && healthy
docker logs wt-pacs-server 2>&1 | grep -E '^(root|bind)='
docker inspect -f '{{.HostConfig.SecurityOpt}}' wt-pacs-server
docker inspect -f 'quota={{.HostConfig.NanoCpus}} pin={{.HostConfig.CpusetCpus}}' wt-pacs-server
grep Cpus_allowed_list "/proc/$(docker inspect -f '{{.State.Pid}}' wt-pacs-server)/status"
site "$COMMIT"
nginx -T 2>/dev/null | grep -E '^# configuration file .*zz-wt-pacs.conf'
curl -skv "https://$ADDR/" -o /dev/null 2>&1 | grep -E '^< HTTP|subject:' | diff /tmp/wt-pacs-default.before -
check "$COMMIT"

cat > /etc/letsencrypt/renewal-hooks/deploy/wt-pacs <<EOF
#!/bin/sh
[ "\$RENEWED_LINEAGE" = "$(dirname "$CHAIN")" ] || exit 0
install -o 10001 -m 0644 "$CHAIN" /etc/wt-pacs/tls/cert.pem && install -o 10001 -m 0600 "$KEY" /etc/wt-pacs/tls/key.pem && docker restart wt-pacs-server
EOF
chmod 0755 /etc/letsencrypt/renewal-hooks/deploy/wt-pacs

renew
ufw allow 4433
send "https://$NAME/visit-report" 204
kept 0 1
