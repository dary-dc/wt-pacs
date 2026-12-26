set -euxo pipefail
PS4='+ ${EPOCHREALTIME} '
COMMIT=1a5f523243b4f87f1013ac2853f1e0a3dcb445a9 NAME=viewer.test ADDR=127.0.0.1 LISTEN=127.0.0.1:443\ http2 SITES=/etc/nginx/sites-enabled FROM=/opt/series SERIES=us_cine_smoke NEW=1a5f523243b4f87f1013ac2853f1e0a3dcb445a9 INNER=8765
CHAIN=/etc/ssl/host/viewer.test.chain KEY=/etc/ssl/host/viewer.test.key CORES=--cpus\ 2 VISIT_REPORTS=1 SERVER_FLAGS=--congestion\ bbr
H2=""
render() {
  docker run --rm --entrypoint sh -e SERIES="$SERIES" -e HTTP_LISTEN="$LISTEN ssl" \
    -e TLS_LISTEN="$H2 ssl_certificate $CHAIN; ssl_certificate_key $KEY;" -e WT_ORIGINS="https://$NAME:4433 wss://$NAME:4433" -e WEBSOCKET= \
    "ghcr.io/dary-dc/wt-pacs-web:$1" -c 'envsubst "\${SERIES} \${HTTP_LISTEN} \${TLS_LISTEN} \${WT_ORIGINS} \${WEBSOCKET}" < /etc/nginx/templates/wt-pacs.conf.template' |
    sed -e "s/server_name  _;/server_name $NAME;/" -e "s#alias /studies/#alias /srv/wt-pacs-studies/#"
}
docker pull -q "ghcr.io/dary-dc/wt-pacs-web:$COMMIT" && render "$COMMIT" > "site-$COMMIT.conf"
docker rmi "ghcr.io/dary-dc/wt-pacs-web:$COMMIT" >/dev/null
grep -nE '^\s*(listen|server_name|ssl_certificate|ssl_certificate_key|http2|include) ' "site-$COMMIT.conf"

