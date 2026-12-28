set -euxo pipefail
PS4='+ ${EPOCHREALTIME} '
COMMIT=f893d77432e439190d79b935c7c9e20d022d752a NAME=viewer.test ADDR=127.0.0.1 EMAIL=nobody@viewer.test FROM=/opt/series SERIES=us_cine_smoke NEW=f893d77432e439190d79b935c7c9e20d022d752a
CORES=--cpus\ 2 VISIT_REPORTS=1
set -o pipefail
healthy() {
  for _ in $(seq 30); do
    [ "$(docker inspect -f '{{.State.Health.Status}}' "wt-pacs-$1")" = healthy ] && { echo "$1 healthy"; return; }; sleep 2
  done
  docker logs --tail 20 "wt-pacs-$1"; return 1
}

start() {
  docker run -d --name wt-pacs-server --restart unless-stopped --network host $CORES \
    --ulimit memlock=67108864 --ulimit nofile=65535 --security-opt seccomp=/etc/wt-pacs/seccomp-uring.json \
    -e SERIES="$SERIES" -e WT_URL="https://$NAME:4433/" -e EVERY_SERIES=1 \
    -v /srv/wt-pacs-studies:/studies:ro -v wt-pacs-transport:/run/wt-pacs -v /etc/wt-pacs/tls:/supplied:ro \
    --health-cmd "series-probe --addr $ADDR:4433 --cert-pem /certs/serving.pem" --health-interval 2s \
    --health-timeout 2s --health-retries 15 "ghcr.io/dary-dc/wt-pacs-server:$1" --bind "$ADDR" --websocket && healthy server &&
  docker run -d --name wt-pacs-web --restart unless-stopped -p "$ADDR:443:443" \
    -e SERIES="$SERIES" -e WT_URL="https://$NAME:4433/" -e VISIT_REPORTS="$VISIT_REPORTS" \
    -v /srv/wt-pacs-studies:/studies:ro -v wt-pacs-transport:/srv/wt-pacs/wt:ro -v /etc/wt-pacs/tls:/tls:ro \
    -v wt-pacs-reports:/reports --health-cmd "wget -q -O /dev/null http://127.0.0.1:8765/" --health-interval 2s \
    --health-timeout 2s --health-retries 15 "ghcr.io/dary-dc/wt-pacs-web:$1" && healthy web
}

check() {
  docker inspect -f '{{.Config.Image}}' wt-pacs-server wt-pacs-web | diff - <(printf 'ghcr.io/dary-dc/wt-pacs-%s:%s\n' server "$1" web "$1") &&
  curl -fsS "https://$NAME/wt/$SERIES/dev-transport.json" | grep -F "\"wt_url\": \"https://$NAME:4433/id/" | grep -F '"cert_sha256": ""' &&
  curl -fsS -o /dev/null -D - "https://$NAME/" | grep -i '^cross-origin-embedder-policy: require-corp' &&
  curl -fsS -o /dev/null -w 'HTTP/%{http_version}\n' "https://$NAME/" | grep -x HTTP/2 &&
  curl -fsS "https://$NAME/series/metadata" | cmp - "/srv/wt-pacs-studies/$SERIES.metadata.json" &&
  curl -sS -o /dev/null -w '%{http_code}\n' "https://$NAME/visit-report" | grep -x "$([ "$VISIT_REPORTS" = 1 ] && echo 204 || echo 404)"
}

# A test authority's leaf for NAME, written as certbot writes its pair.
leaf() {
  (cd /tmp/ca &&
    openssl req -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -subj "/CN=$NAME" -keyout "$1.key" -out "$1.csr" 2>/dev/null &&
    openssl x509 -req -in "$1.csr" -CA ca.pem -CAkey ca.key -CAcreateserial -days 2 -extfile ext -out "$1.crt" 2>/dev/null) &&
  install -d "/etc/letsencrypt/live/$NAME" && cat "/tmp/ca/$1.crt" /tmp/ca/ca.pem > "/etc/letsencrypt/live/$NAME/fullchain.pem" &&
  install -m 0600 "/tmp/ca/$1.key" "/etc/letsencrypt/live/$NAME/privkey.pem"
}
# A renewal as certbot makes one: a new leaf where the certificate is, the hook for another lineage, then the page's renewal.
renew() {
  leaf renewed
  RENEWED_LINEAGE=/etc/letsencrypt/live/other.test /etc/letsencrypt/renewal-hooks/deploy/wt-pacs
  if cmp -s "/etc/letsencrypt/live/$NAME/fullchain.pem" /etc/wt-pacs/tls/cert.pem; then echo "the hook acted on another lineage"; return 1; fi
  want=$(openssl x509 -in /tmp/ca/renewed.crt -noout -fingerprint -sha256)
}
served() {
  for port in 4433 443; do
    [ "$(openssl s_client -connect "$ADDR:$port" -servername "$NAME" </dev/null 2>/dev/null | openssl x509 -noout -fingerprint -sha256)" = "$want" ]
  done
}
# The profile on disk marked (defaultErrnoRet 38, which no commit serves) and both containers recreated under it,
# so the update is seen to start under NEW's and the way back to keep the profile its container was created with.
stale_profile() {
  python3 -I -c 'import json, sys; d = json.load(open(sys.argv[1])); d["defaultErrnoRet"] = 38; print(json.dumps(d))' \
    /etc/wt-pacs/seccomp-uring.json > /tmp/stale.json && install -m 0644 /tmp/stale.json /etc/wt-pacs/seccomp-uring.json
  docker rm -f wt-pacs-web wt-pacs-server && start "$COMMIT" && profile stale
}
# $1 stale: the running server holds the marked profile; new: it holds one with io_uring and without the mark.
profile() {
  local held; held=$(docker inspect -f '{{range .HostConfig.SecurityOpt}}{{println .}}{{end}}' wt-pacs-server)
  if [ "$1" = stale ]; then grep -Eq '"defaultErrnoRet": ?38' <<< "$held"
  else ! grep -Eq '"defaultErrnoRet": ?38' <<< "$held" && grep -q io_uring_setup <<< "$held"; fi
}
# A team's report and an automated one sent; $1 the team's reports kept so far, none when the page offers none.
reports() {
  local want=204; [ "$VISIT_REPORTS" = 1 ] || want=404
  for from in team automated; do
    curl -sS -o /dev/null -w '%{http_code}\n' -H "Origin: https://$NAME" --data "{\"schema\":4,\"from\":\"$from\",\"visit\":\"new-machine\"}" "https://$NAME/visit-report" | grep -x "$want"
  done
  [ "$(docker exec wt-pacs-web cat /reports/visits.log 2>/dev/null | wc -l)" = $(( $1 * VISIT_REPORTS )) ]
  if docker exec wt-pacs-web cat /reports/visits.log 2>/dev/null | grep -q automated; then echo "an automated visit kept"; return 1; fi
}
# Armed, the next download from the raw host fails as curl 8.5.0 -f does on a 503: exit 22, the -o file untouched.
curl() {
  if [ -e /tmp/fail-raw ] && [[ " $* " == *" https://raw.githubusercontent.com/"* ]]; then
    rm /tmp/fail-raw; echo "curl: (22) The requested URL returned error: 503" >&2; return 22
  fi
  command curl "$@"
}
# What a failed update must leave as it found: both containers, their start, their image, the profile on disk.
serving() {
  docker inspect -f '{{.Id}} {{.State.StartedAt}} {{.State.Running}} {{.Config.Image}}' wt-pacs-server wt-pacs-web &&
  sha256sum /etc/wt-pacs/seccomp-uring.json
}
untouched() {
  [ "$(serving)" = "$1" ] && ! docker container inspect wt-pacs-server-previous >/dev/null 2>&1 &&
  ! docker container inspect wt-pacs-web-previous >/dev/null 2>&1
}
docker rm -f wt-pacs-web wt-pacs-server && docker volume rm wt-pacs-transport
docker volume rm wt-pacs-reports
docker rmi "ghcr.io/dary-dc/wt-pacs-server:$COMMIT" "ghcr.io/dary-dc/wt-pacs-web:$COMMIT"
rm -f /etc/wt-pacs/seccomp-uring.json
rm -rf /srv/wt-pacs-studies
rm -rf "/etc/letsencrypt/live/$NAME"
rm -rf /etc/wt-pacs /etc/letsencrypt/renewal-hooks/deploy/wt-pacs
if ufw status | grep -q '^Status: active'; then for p in 80/tcp 443/tcp 4433/tcp 4433/udp; do ufw delete allow "$p"; done; fi
NEEDRESTART_SUSPEND=1 apt-get purge -y -q --autoremove docker.io containerd runc certbot && rm -rf /var/lib/docker /var/lib/containerd /etc/docker /etc/letsencrypt /var/lib/letsencrypt /var/log/letsencrypt

