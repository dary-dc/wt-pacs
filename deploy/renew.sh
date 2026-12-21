#!/bin/sh
# A renewed certificate into TLS_DIR, the running servers restarted onto it and nginx reloaded: deploy/README.md §Why each step.
# certbot's --deploy-hook sets RENEWED_LINEAGE and RENEWED_DOMAINS; by hand, `deploy/renew.sh <dir with fullchain.pem and privkey.pem>`.
set -eu
cd "$(dirname "$(readlink -f "$0")")/.."    # through the hooks folder's link too
host=$(sed -n 's#^WT_URL=[a-z]*://\([^:/]*\).*#\1#p' deploy/.env)
# certbot runs every hook for every certificate it renews on the host: only WT_URL's is taken (deploy/README.md §Renewal).
if [ $# = 0 ]; then
  case " ${RENEWED_DOMAINS:-} " in
    *" ${host:-127.0.0.1} "*) ;;
    *) echo "renewed ${RENEWED_DOMAINS:-nothing}, not ${host:-127.0.0.1}: nothing done"; exit 0 ;;
  esac
fi
src=${1:-${RENEWED_LINEAGE:?a directory holding fullchain.pem and privkey.pem}}
tls=$(sed -n 's/^TLS_DIR=//p' deploy/.env)
[ -n "$tls" ] || { echo "deploy/.env names no TLS_DIR" >&2; exit 1; }
umask 077
# One command a line: set -e ignores a failure inside an && list, and both files are ready before either moves.
install -m 0644 "$src/fullchain.pem" "$tls/.cert.pem"
install -m 0600 "$src/privkey.pem" "$tls/.key.pem"
chown 10001 "$tls/.key.pem"
mv -f "$tls/.cert.pem" "$tls/cert.pem"
mv -f "$tls/.key.pem" "$tls/key.pem"
D="docker compose -f deploy/compose.yml -f deploy/compose.host.yml"
servers=$($D ps --services | grep -vx web || true)
[ -z "$servers" ] || $D restart $servers    # a bare restart starts every stopped service
$D exec -T web nginx -s reload
