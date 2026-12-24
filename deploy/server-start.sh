#!/bin/sh
# The server container's start: a fresh certificate (a hash-pinned one must stay under 14 days), the transport file
# naming it, written whole, then the server — restarted by `timeout` before the certificate ages out. deploy/README.md
# A certificate at /supplied (cert.pem, key.pem) is used instead, with no hash and no timer: deploy/renew.sh renews it.
set -eu
: "${SERIES:=us_cine_smoke}" "${WT_URL:=https://127.0.0.1:4433/}" "${RESTART_AFTER:=9d}" "${CLIENT:=ts}" "${EVERY_SERIES:=}" "${WS_URL:=}"
case "${VISIT_REPORTS:-0}" in 0 | 1) ;; *) echo "VISIT_REPORTS \"$VISIT_REPORTS\" is neither 0 nor 1" >&2; exit 1 ;; esac
umask 077
# Emptied on every start, so no series of an earlier EVERY_SERIES start stays listed or served.
find /run/wt-pacs/ -mindepth 1 -delete
cert=/certs/cert.pem key=/certs/key.pem
if [ -f /supplied/cert.pem ] && [ -f /supplied/key.pem ]; then
  cert=/supplied/cert.pem key=/supplied/key.pem hash="" RESTART_AFTER=0
else
  openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$key" -out "$cert" \
    -days 10 -nodes -subj /CN=localhost -addext basicConstraints=critical,CA:FALSE \
    -addext keyUsage=critical,digitalSignature -addext extendedKeyUsage=serverAuth \
    -addext "subjectAltName=DNS:localhost,IP:127.0.0.1" 2>/dev/null
  hash=$(openssl x509 -in "$cert" -outform DER | openssl dgst -sha256 | awk '{print $2}')
fi
# The healthcheck's `series-probe` trusts the certificate this link names: deploy/README.md §Health.
ln -sf "$cert" /certs/serving.pem
# Kept only on a certificate the browser trusts, which a beacon needs: deploy/README.md §Visit reports.
reports="" reports_url=""
if [ "${VISIT_REPORTS:-0}" = 1 ] && [ -z "$hash" ]; then
  reports="--reports /reports"
  reports_url="${WT_URL%/}/visit-report"
  ws_host=${WS_URL#*://}
  [ -z "$WS_URL" ] || reports_url="https://${ws_host%/}/id/visit-report"
fi
if [ -n "$EVERY_SERIES" ]; then
  # Every series of /studies from one server, listed at `/`, each opened by `?series=<id>`: deploy/README.md §Several series.
  series-root.sh /studies /run/wt-pacs/ "$WT_URL" "$hash" "$CLIENT" "$WS_URL" "$reports_url"
  cp "/run/wt-pacs/$SERIES/dev-transport.json" /run/wt-pacs/.dev-transport.json
  chmod 0644 /run/wt-pacs/.dev-transport.json
  mv -f /run/wt-pacs/.dev-transport.json /run/wt-pacs/dev-transport.json
  # shellcheck disable=SC2086 # $reports is a flag and its value, or nothing
  exec timeout "$RESTART_AFTER" series-server --root /run/wt-pacs/root --cert-pem "$cert" --key-pem "$key" $reports "$@"
fi
# One series answers on any path, so the WebSocket's is any under nginx's `location /id/`.
ws=""; [ -z "$WS_URL" ] || ws=$(printf ', "ws_url": "%s/id/"' "${WS_URL%/}")
[ -z "$reports_url" ] || ws=$(printf '%s, "reports_url": "%s"' "$ws" "$reports_url")
printf '{"wt_url": "%s"%s, "cert_sha256": "%s", "client": "%s"}\n' "$WT_URL" "$ws" "$hash" "$CLIENT" > /run/wt-pacs/.dev-transport.json
chmod 0644 /run/wt-pacs/.dev-transport.json
mv -f /run/wt-pacs/.dev-transport.json /run/wt-pacs/dev-transport.json
# shellcheck disable=SC2086 # $reports is a flag and its value, or nothing
exec timeout "$RESTART_AFTER" series-server --series "/studies/$SERIES.sbnd" --cert-pem "$cert" \
  --key-pem "$key" $reports "$@"
