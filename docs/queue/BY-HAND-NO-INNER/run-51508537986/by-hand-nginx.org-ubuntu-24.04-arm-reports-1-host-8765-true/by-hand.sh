set -euxo pipefail
PS4='+ ${EPOCHREALTIME} '
COMMIT=d38be878bec8abc4a3deb817327e7824cc1a50d5 NAME=viewer.test ADDR=127.0.0.1 LISTEN=443 SITES=/etc/nginx/conf.d FROM=/opt/series SERIES=us_cine_smoke NEW=8d8f81d40729279b67418e8ee5c2dc67db143591
CHAIN=/etc/ssl/host/viewer.test.chain KEY=/etc/ssl/host/viewer.test.key CORES=--cpuset-cpus\ 2\,3 VISIT_REPORTS=1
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
  docker run --rm --entrypoint sh -e SERIES="$SERIES" -e EXACT_SERIES= -e HTTP_LISTEN="$LISTEN ssl" \
    -e TLS_LISTEN="$H2 ssl_certificate $CHAIN; ssl_certificate_key $KEY;" \
    -e WT_ORIGINS="https://$NAME:4433 wss://$NAME:4433" -e VISIT_REPORTS="$VISIT_REPORTS" -e WEBSOCKET= \
    "ghcr.io/dary-dc/wt-pacs-web:$1" -c 'VISIT_REPORT=$([ "$VISIT_REPORTS" = 1 ] && sed "s#/reports/#/var/lib/wt-pacs-reports/#" \
      /etc/nginx/templates/visit-report.conf) envsubst "\${SERIES} \${EXACT_SERIES} \${HTTP_LISTEN} \${TLS_LISTEN} \${WT_ORIGINS} \${VISIT_REPORT} \${WEBSOCKET}" < /etc/nginx/templates/wt-pacs.conf.template' |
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

# A renewal as certbot makes one: a new leaf where CHAIN and KEY are, then the hook for another lineage and for CHAIN's.
renew() {
  (cd /tmp/ca &&
    openssl req -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -subj /CN=viewer.test -keyout renewed.key -out renewed.csr 2>/dev/null &&
    openssl x509 -req -in renewed.csr -CA ca.pem -CAkey ca.key -CAcreateserial -days 2 -extfile ext.viewer -out renewed.crt 2>/dev/null &&
    cat renewed.crt ca.pem > "$CHAIN" && install -m 0600 renewed.key "$KEY")
  RENEWED_LINEAGE=/etc/letsencrypt/live/other.test /etc/letsencrypt/renewal-hooks/deploy/wt-pacs
  if cmp -s "$CHAIN" /etc/wt-pacs/tls/cert.pem; then echo "the hook acted on another lineage"; return 1; fi
  RENEWED_LINEAGE="$(dirname "$CHAIN")" /etc/letsencrypt/renewal-hooks/deploy/wt-pacs && healthy
  served=$(openssl s_client -connect "$ADDR:4433" -servername "$NAME" </dev/null 2>/dev/null | openssl x509 -noout -fingerprint -sha256)
  [ "$served" = "$(openssl x509 -in /tmp/ca/renewed.crt -noout -fingerprint -sha256)" ]
}
# The profile on disk marked (defaultErrnoRet 38, which no commit serves) and the server recreated under it,
# so the update is seen to start under NEW's and the way back to keep the profile its container was created with.
stale_profile() {
  python3 -I -c 'import json, sys; d = json.load(open(sys.argv[1])); d["defaultErrnoRet"] = 38; print(json.dumps(d))' \
    /etc/wt-pacs/seccomp-uring.json > /tmp/stale.json && install -m 0644 /tmp/stale.json /etc/wt-pacs/seccomp-uring.json
  docker rm -f wt-pacs-server && start "$COMMIT" && healthy && profile stale
}
# $1 stale: the running server holds the marked profile; new: it holds one with io_uring and without the mark.
profile() {
  local held; held=$(docker inspect -f '{{range .HostConfig.SecurityOpt}}{{println .}}{{end}}' wt-pacs-server)
  if [ "$1" = stale ]; then grep -Eq '"defaultErrnoRet": ?38' <<< "$held"
  else ! grep -Eq '"defaultErrnoRet": ?38' <<< "$held" && grep -q io_uring_setup <<< "$held"; fi
}
hops() { if [ -f /var/log/nginx/host-8765.log ]; then wc -l < /var/log/nginx/host-8765.log; else echo 0; fi; }
# A team's report and an automated one sent, none reaching the host's 8765; $1 the team's reports kept so far, none when the page offers none.
reports() {
  local want=204 before; [ "$VISIT_REPORTS" = 1 ] || want=404
  before=$(hops)
  for from in team automated; do
    curl -sS -o /dev/null -w '%{http_code}\n' -H "Origin: https://$NAME" --data "{\"schema\":4,\"from\":\"$from\",\"visit\":\"by-hand\"}" "https://$NAME/visit-report" | grep -x "$want"
  done
  [ "$(cat /var/lib/wt-pacs-reports/visits.log 2>/dev/null | wc -l)" = $(( $1 * VISIT_REPORTS )) ]
  [ "$(hops)" = "$before" ]
  if grep -q automated /var/lib/wt-pacs-reports/visits.log 2>/dev/null; then echo "an automated visit kept"; return 1; fi
}
# Back on OLD, whose receiver hops to 8765: a team's report is not 204 and is not kept; $1 as reports'.
unkept() {
  curl -sS -o /dev/null -w '%{http_code}\n' -H "Origin: https://$NAME" --data '{"schema":4,"from":"team","visit":"old"}' "https://$NAME/visit-report" | grep -vx 204
  [ "$(cat /var/lib/wt-pacs-reports/visits.log 2>/dev/null | wc -l)" = $(( $1 * VISIT_REPORTS )) ]
  echo "the host's 8765 answered $(hops) hop(s)"
}
# A rotation as the page gives it: the log renamed, nginx reopens, a team's report lands in the new file.
reopen() {
  [ "$VISIT_REPORTS" = 1 ] || return 0
  mv /var/lib/wt-pacs-reports/visits.log /var/lib/wt-pacs-reports/visits.log.1 && nginx -s reopen && sleep 2
  curl -sS -o /dev/null -w '%{http_code}\n' -H "Origin: https://$NAME" --data '{"schema":4,"from":"team","visit":"reopen"}' "https://$NAME/visit-report" | grep -x 204
  [ "$(wc -l < /var/lib/wt-pacs-reports/visits.log)" = 1 ]
  [ "$(wc -l < /var/lib/wt-pacs-reports/visits.log.1)" = 2 ]
  stat -c '%U %a' /var/lib/wt-pacs-reports /var/lib/wt-pacs-reports/visits.log
  if grep -F '[emerg]' /var/log/nginx/error.log | grep -F visits.log; then return 1; fi
}
echo install > /tmp/by-hand/phase
uname -m; docker version -f 'docker {{.Server.Version}}'; nproc; free -m | sed -n 2p
nginx -V 2>&1 | head -n1; nginx -V 2>&1 | grep -o -- --with-http_v2_module || echo "no HTTP/2 module"
nginx -T 2>/dev/null | grep -E '^\s*include |listen[^;]*\b443\b'
empty 'ss -Hlntu | grep -E ":4433\s"'
empty 'docker ps -a --format "{{.Names}}" | grep -E "^wt-pacs-"'
empty 'ls -d /srv/wt-pacs /srv/wt-pacs-* /etc/wt-pacs /var/lib/wt-pacs-reports /etc/letsencrypt/renewal-hooks/deploy/wt-pacs 2>/dev/null'
empty 'nginx -T 2>/dev/null | grep -E "server_name[^;]*[[:space:]]$NAME[[:space:];]|\\\$(revalidate|visit_kept|visit_foreign|hsts)\b|zone=visit_report_|log_format +visit_report|upstream +visit_report_body\b"'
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

echo certbot > /tmp/by-hand/phase
cat > /etc/letsencrypt/renewal-hooks/deploy/wt-pacs <<EOF
#!/bin/sh
[ "\$RENEWED_LINEAGE" = "$(dirname "$CHAIN")" ] || exit 0
install -o 10001 -m 0644 "$CHAIN" /etc/wt-pacs/tls/cert.pem && install -o 10001 -m 0600 "$KEY" /etc/wt-pacs/tls/key.pem && docker restart wt-pacs-server
EOF
chmod 0755 /etc/letsencrypt/renewal-hooks/deploy/wt-pacs

renew
echo update > /tmp/by-hand/phase
stale_profile
docker pull -q "ghcr.io/dary-dc/wt-pacs-server:$NEW" && page "$NEW"
curl -fsSL "https://raw.githubusercontent.com/dary-dc/wt-pacs/$NEW/deploy/seccomp-uring.json" -o /etc/wt-pacs/seccomp-uring.json
docker stop wt-pacs-server && docker rename wt-pacs-server wt-pacs-server-previous
start "$NEW" && healthy && link "$NEW"
cmp -s "/etc/wt-pacs/site-$NEW.conf" "$SITES/zz-wt-pacs.conf" || site "$NEW"
check "$NEW"

profile new
reports 1
echo back > /tmp/by-hand/phase
docker rm -f wt-pacs-server && docker rename wt-pacs-server-previous wt-pacs-server && docker start wt-pacs-server && healthy
link "$COMMIT"
cmp -s "/etc/wt-pacs/site-$COMMIT.conf" "$SITES/zz-wt-pacs.conf" || site "$COMMIT"
check "$COMMIT"
rm -rf "/srv/wt-pacs-pages/$NEW" "/etc/wt-pacs/site-$NEW.conf"; docker rmi "ghcr.io/dary-dc/wt-pacs-server:$NEW"

profile stale
unkept 1
echo update-again > /tmp/by-hand/phase
docker pull -q "ghcr.io/dary-dc/wt-pacs-server:$NEW" && page "$NEW"
curl -fsSL "https://raw.githubusercontent.com/dary-dc/wt-pacs/$NEW/deploy/seccomp-uring.json" -o /etc/wt-pacs/seccomp-uring.json
docker stop wt-pacs-server && docker rename wt-pacs-server wt-pacs-server-previous
start "$NEW" && healthy && link "$NEW"
cmp -s "/etc/wt-pacs/site-$NEW.conf" "$SITES/zz-wt-pacs.conf" || site "$NEW"
check "$NEW"

reports 2
echo keep > /tmp/by-hand/phase
docker rm wt-pacs-server-previous
docker rmi "ghcr.io/dary-dc/wt-pacs-server:$COMMIT"
rm -rf "/srv/wt-pacs-pages/$COMMIT" "/etc/wt-pacs/site-$COMMIT.conf"
COMMIT=$NEW

echo reopen > /tmp/by-hand/phase
reopen
