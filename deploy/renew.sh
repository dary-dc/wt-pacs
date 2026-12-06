#!/bin/sh
# A renewed certificate into TLS_DIR, the running servers restarted onto it and nginx reloaded: deploy/README.md §Why each step.
# certbot's --deploy-hook sets RENEWED_LINEAGE; by hand, `deploy/renew.sh <dir with fullchain.pem and privkey.pem>`.
set -eu
src=${1:-${RENEWED_LINEAGE:?a directory holding fullchain.pem and privkey.pem}}
cd "$(dirname "$0")/.."
tls=$(sed -n 's/^TLS_DIR=//p' deploy/.env)
[ -n "$tls" ] || { echo "deploy/.env names no TLS_DIR" >&2; exit 1; }
umask 077
install -m 0644 "$src/fullchain.pem" "$tls/.cert.pem" && mv -f "$tls/.cert.pem" "$tls/cert.pem"
install -m 0600 "$src/privkey.pem" "$tls/.key.pem" && chown 10001 "$tls/.key.pem" && mv -f "$tls/.key.pem" "$tls/key.pem"
D="docker compose -f deploy/compose.yml -f deploy/compose.host.yml"
$D restart $($D ps --services | grep -vx web)
$D exec -T web nginx -s reload
