#!/bin/sh
# Substitute only SERIES, EXACT_SERIES, HTTP_LISTEN, TLS_LISTEN, WT_ORIGINS, VISIT_REPORT, WEBSOCKET, MEDIA_SRC and ELEMENT, so nginx's own $uri survives envsubst. TLS when /tls holds a certificate.
set -eu
: "${SERIES:=us_cine_smoke}" "${WT_URL:=https://127.0.0.1:4433/}" "${EXACT_SERIES:=}" "${EXACT_WT_URL:=https://127.0.0.1:4434/}" "${WS_UPSTREAM:=}"
# The WebSocket client (`?client=ws`) dials the same host and port as wss:, which Chromium's connect-src does not take from https:.
origin() { printf '%s' "$1" | sed -E 's#^https://([^/]+).*#https://\1 wss://\1#'; }
WT_ORIGINS=$(origin "$WT_URL")
if [ -n "$EXACT_SERIES" ]; then
  printf '%s' "$EXACT_SERIES" | grep -Eqx '[A-Za-z0-9_.-]+' && [ "$EXACT_SERIES" != . ] && [ "$EXACT_SERIES" != .. ] \
    || { echo "EXACT_SERIES \"$EXACT_SERIES\" is not a series id" >&2; exit 1; }
  grep -Eq "\"exactSeries\" *: *\"$EXACT_SERIES\"" "/studies/$SERIES.metadata.json" \
    || { echo "/studies/$SERIES.metadata.json names no exactSeries \"$EXACT_SERIES\"" >&2; exit 1; }
  WT_ORIGINS="$WT_ORIGINS $(origin "$EXACT_WT_URL")"
fi
HTTP_LISTEN=8765 TLS_LISTEN=""
if [ -f /tls/cert.pem ] && [ -f /tls/key.pem ]; then
  # With 443 served, plain HTTP answers inside the container alone: the healthcheck and the visit report's hop.
  HTTP_LISTEN=127.0.0.1:8765
  TLS_LISTEN="listen 443 ssl; http2 on; ssl_certificate /tls/cert.pem; ssl_certificate_key /tls/key.pem;"
fi
# VISIT_REPORTS=1 keeps the reports users chose to send in /reports/visits.log: deploy/README.md §Visit reports.
VISIT_REPORT=""
if [ "${VISIT_REPORTS:-}" = 1 ]; then
  VISIT_REPORT=$(cat /etc/nginx/templates/visit-report.conf)
fi
# WS_UPSTREAM, the server's WebSocket listener as host:port, is tunnelled to from `/id/`: deploy/README.md §The WebSocket on 443.
WEBSOCKET=""
if [ -n "$WS_UPSTREAM" ]; then
  printf '%s' "$WS_UPSTREAM" | grep -Eqx '[A-Za-z0-9.-]+:[0-9]{1,5}' || { echo "WS_UPSTREAM \"$WS_UPSTREAM\" is not host:port" >&2; exit 1; }
  export WS_UPSTREAM
  WEBSOCKET=$(envsubst '${WS_UPSTREAM}' < /etc/nginx/templates/websocket.conf)
fi
# An image carrying the element view lets its video play the view worker's media source and the series' MP4, served over
# HTTP/3 beside TLS: deploy/README.md §Dev and prod images. The stream buffer bounds a response's rate and an abort's waste:
# docs/design/us-element-play.md §8.
MEDIA_SRC="" ELEMENT=""
if [ -d /srv/wt-pacs/client/view-element ]; then
  MEDIA_SRC="media-src 'self' blob:; "
  ELEMENT=$(envsubst '${SERIES}' < /etc/nginx/templates/element.conf)
  [ -z "$TLS_LISTEN" ] || TLS_LISTEN="$TLS_LISTEN listen 443 quic reuseport; http3_stream_buffer_size 1m; add_header Alt-Svc 'h3=\":443\"; ma=86400' always;"
fi
export SERIES EXACT_SERIES HTTP_LISTEN TLS_LISTEN WT_ORIGINS VISIT_REPORT WEBSOCKET MEDIA_SRC ELEMENT
envsubst '${SERIES} ${EXACT_SERIES} ${HTTP_LISTEN} ${TLS_LISTEN} ${WT_ORIGINS} ${VISIT_REPORT} ${WEBSOCKET} ${MEDIA_SRC} ${ELEMENT}' < /etc/nginx/templates/wt-pacs.conf.template > /etc/nginx/conf.d/default.conf
exec nginx -g 'daemon off;'
