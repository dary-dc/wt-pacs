#!/bin/sh
# Substitute only SERIES, HTTP_LISTEN, TLS_LISTEN, WT_ORIGINS and WEBSOCKET, so nginx's own $uri survives envsubst. TLS when /tls holds a certificate.
set -eu
: "${SERIES:=us_cine_smoke}" "${WT_URL:=https://127.0.0.1:4433/}" "${WS_UPSTREAM:=}" "${WS_URL:=}"
# The WebSocket client (`?client=ws`) dials the same host and port as wss:, which Chromium's connect-src does not take from https:.
origin() { printf '%s' "$1" | sed -E 's#^https://([^/]+).*#https://\1 wss://\1#'; }
WT_ORIGINS=$(origin "$WT_URL")
# WS_URL, when web is given it, is the WebSocket on another port than WT_URL's: deploy/README.md §The WebSocket on 443.
if [ -n "$WS_URL" ]; then
  printf '%s' "$WS_URL" | grep -Eqx 'wss://[A-Za-z0-9.-]+(:[0-9]{1,5})?/?' || { echo "WS_URL \"$WS_URL\" is not wss://host[:port]/" >&2; exit 1; }
  WT_ORIGINS="$WT_ORIGINS ${WS_URL%/}"
fi
HTTP_LISTEN=8765 TLS_LISTEN=""
if [ -f /tls/cert.pem ] && [ -f /tls/key.pem ]; then
  # With 443 served, plain HTTP answers inside the container alone: the healthcheck.
  HTTP_LISTEN=127.0.0.1:8765
  # Keep-alive ends a tunnel whose reader vanished while idle: deploy/README.md §The WebSocket on 443.
  # TLS_ADDR, web on the host's network, binds the address the published port did: deploy/README.md §Visit reports.
  [ -z "${TLS_ADDR:-}" ] || printf '%s' "$TLS_ADDR" | grep -Eqx '([0-9]{1,3}[.]){3}[0-9]{1,3}' \
    || { echo "TLS_ADDR \"$TLS_ADDR\" is not an IPv4 address" >&2; exit 1; }
  TLS_LISTEN="listen ${TLS_ADDR:+$TLS_ADDR:}443 ssl so_keepalive=20s:5s:2; http2 on; ssl_certificate /tls/cert.pem; ssl_certificate_key /tls/key.pem;"
fi
# WS_UPSTREAM, the server's WebSocket listener as host:port, is tunnelled to from `/id/`: deploy/README.md §The WebSocket on 443.
WEBSOCKET=""
if [ -n "$WS_UPSTREAM" ]; then
  printf '%s' "$WS_UPSTREAM" | grep -Eqx '[A-Za-z0-9.-]+:[0-9]{1,5}' || { echo "WS_UPSTREAM \"$WS_UPSTREAM\" is not host:port" >&2; exit 1; }
  export WS_UPSTREAM
  WEBSOCKET=$(envsubst '${WS_UPSTREAM}' < /etc/nginx/templates/websocket.conf)
fi
export SERIES HTTP_LISTEN TLS_LISTEN WT_ORIGINS WEBSOCKET
envsubst '${SERIES} ${HTTP_LISTEN} ${TLS_LISTEN} ${WT_ORIGINS} ${WEBSOCKET}' < /etc/nginx/templates/wt-pacs.conf.template > /etc/nginx/conf.d/default.conf
exec nginx -g 'daemon off;'
