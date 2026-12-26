set -euxo pipefail
PS4='+ ${EPOCHREALTIME} '
COMMIT=1a5f523243b4f87f1013ac2853f1e0a3dcb445a9 NAME=viewer.test ADDR=127.0.0.1 LISTEN=127.0.0.1:443 SITES=/etc/nginx/sites-enabled FROM=/opt/series SERIES=us_cine_smoke NEW=1a5f523243b4f87f1013ac2853f1e0a3dcb445a9 INNER=8765
CHAIN=/etc/ssl/host/viewer.test.chain KEY=/etc/ssl/host/viewer.test.key CORES=--cpus\ 2 VISIT_REPORTS=1 SERVER_FLAGS=''
set -o pipefail
H2=""
v=$(nginx -v 2>&1 | sed -n 's#^nginx version: nginx/\([0-9.]*\).*#\1#p')
if nginx -V 2>&1 | grep -q -- --with-http_v2_module && [ "$(printf '1.25.1\n%s\n' "$v" | sort -V | head -n1)" = 1.25.1 ]; then H2="http2 on;"; fi
echo "nginx $v; HTTP/2 for this site: ${H2:-no}"

empty() { local out; out=$(eval "$1") || true; [ -z "$out" ] || { printf '%s\n^ should have been empty\n' "$out"; return 1; }; }

render() {
  docker run --rm --entrypoint sh -e SERIES="$SERIES" -e HTTP_LISTEN="$LISTEN ssl" \
    -e TLS_LISTEN="$H2 ssl_certificate $CHAIN; ssl_certificate_key $KEY;" -e WT_ORIGINS="https://$NAME:4433 wss://$NAME:4433" -e WEBSOCKET= \
    "ghcr.io/dary-dc/wt-pacs-web:$1" -c 'envsubst "\${SERIES} \${HTTP_LISTEN} \${TLS_LISTEN} \${WT_ORIGINS} \${WEBSOCKET}" < /etc/nginx/templates/wt-pacs.conf.template' |
    sed -e "s/server_name  _;/server_name $NAME;/" -e "s#alias /studies/#alias /srv/wt-pacs-studies/#"
}

page() {
  docker pull -q "ghcr.io/dary-dc/wt-pacs-web:$1" &&
  docker create --name wt-pacs-page "ghcr.io/dary-dc/wt-pacs-web:$1" >/dev/null &&
  install -d "/srv/wt-pacs-pages/$1" &&
  docker cp wt-pacs-page:/srv/wt-pacs/. "/srv/wt-pacs-pages/$1/" &&
  rmdir "/srv/wt-pacs-pages/$1/wt" && ln -s /srv/wt-pacs-wt "/srv/wt-pacs-pages/$1/wt" &&
  render "$1" > "/etc/wt-pacs/site-$1.conf" &&
  docker rm wt-pacs-page >/dev/null && docker rmi "ghcr.io/dary-dc/wt-pacs-web:$1" >/dev/null
}

start() {
  docker run -d --name wt-pacs-server --restart unless-stopped --network host $CORES \
    --ulimit memlock=67108864 --ulimit nofile=65535 --security-opt seccomp=/etc/wt-pacs/seccomp-uring.json \
    -e EVERY_SERIES=1 -e SERIES="$SERIES" -e WT_URL="https://$NAME:4433/" -e VISIT_REPORTS="$VISIT_REPORTS" \
    -v /srv/wt-pacs-studies:/studies:ro -v /srv/wt-pacs-wt:/run/wt-pacs -v /etc/wt-pacs/tls:/supplied:ro -v /var/lib/wt-pacs-reports:/reports \
    --health-cmd "series-probe --addr $ADDR:4433 --cert-pem /certs/serving.pem" --health-interval 2s --health-timeout 2s --health-retries 15 \
    "ghcr.io/dary-dc/wt-pacs-server:$1" --bind "$ADDR" --websocket $SERVER_FLAGS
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
  transport=$(curl -fsS "https://$NAME/wt/$SERIES/dev-transport.json") &&
  grep -F "\"wt_url\": \"https://$NAME:4433/id/" <<< "$transport" | grep -F '"cert_sha256": ""' &&
  curl -fsS -o /dev/null -D - "https://$NAME/" | grep -i '^cross-origin-embedder-policy: require-corp' &&
  curl -fsS "https://$NAME/series/metadata" | cmp - "/srv/wt-pacs-studies/$SERIES.metadata.json" &&
  reports_url=$(sed -n 's/.*"reports_url": "\([^"]*\)".*/\1/p' <<< "$transport") &&
  if [ "$VISIT_REPORTS" = 1 ]; then
    curl -sS -o /dev/null -w '%{http_code}\n' -H "Origin: https://$NAME" --data '{"schema":4,"from":"automated","visit":"check"}' "${reports_url:-https://$NAME/visit-report}" | grep -x 204
  else
    [ -z "$reports_url" ] && echo "no reports_url"
  fi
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
# A team's report and an automated one, to $1, each answered $2.
send() {
  for from in team automated; do
    curl -sS -o /dev/null -w '%{http_code}\n' -H "Origin: https://$NAME" --data "{\"schema\":4,\"from\":\"$from\",\"visit\":\"by-hand\"}" "$1" | grep -x "$2"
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
  [ "$day $log" = "$1 $2" ] || { echo "kept: day files $day, visits.log $log; wanted $1, $2"; return 1; }
  if grep -q automated /var/lib/wt-pacs-reports/visits*.log 2>/dev/null; then echo "an automated visit kept"; return 1; fi
}
# $1 the team's reports the server has kept so far, none when the page offers none.
reports() {
  local want=204; [ "$VISIT_REPORTS" = 1 ] || want=404
  send "https://$NAME:4433/visit-report" "$want" && kept $(( $1 * VISIT_REPORTS )) 0
}
# The program that manages nginx adds the site; the page itself never signals nginx.
site() { /usr/local/sbin/nginx-program add "/etc/wt-pacs/site-$1.conf"; }
nginx() { case " $* " in *" -s "*) echo "the page signalled nginx: $*"; return 1 ;; esac; command nginx "$@"; }
echo undo > /tmp/by-hand/phase
/usr/local/sbin/nginx-program remove
docker rm -f wt-pacs-server
rm -f /srv/wt-pacs; rm -rf /srv/wt-pacs-pages/* /etc/wt-pacs/site-*.conf
docker rmi "ghcr.io/dary-dc/wt-pacs-server:$COMMIT"
rm -f /etc/wt-pacs/seccomp-uring.json
rm -f /etc/letsencrypt/renewal-hooks/deploy/wt-pacs
rm -f /etc/wt-pacs/tls/cert.pem /etc/wt-pacs/tls/key.pem
find /srv/wt-pacs-studies -mindepth 1 -delete
rm -rf /var/lib/wt-pacs-reports
rm -rf /etc/wt-pacs /srv/wt-pacs-studies /srv/wt-pacs-pages /srv/wt-pacs-wt


sleep 3
echo after > /tmp/by-hand/phase
