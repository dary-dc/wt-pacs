#!/usr/bin/env bash
# One JSON of the server's counts so far: WebSocket upgrades, WebTransport sessions, the relay's tunnels and moves.
#   counts.sh COMPOSE_PROJECT OUT
P=$1 OUT=$2
ws=$(docker logs "$P-web-1" 2>&1 | grep -cE '"GET /id/[^ ]* HTTP/1.1" 101' || true)
wt=$(docker logs "$P-server-1" 2>&1 | grep -c 'session path' || true)
tunnels=$(grep -cE 'stream (closed|ended)' "$OUT/relay-server.log" || true)
moves=$(grep -c 'peer moved' "$OUT/relay-server.log" || true)
printf '{"websocket": %d, "webtransport": %d, "tunnels": %d, "moves": %d}\n' "$ws" "$wt" "$tunnels" "$moves"
