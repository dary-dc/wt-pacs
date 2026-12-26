#!/usr/bin/env bash
# serve.sh's server and relay with the server's UDP dropped: the relay's fall to TCP finds the server's WebSocket and a
# fill through the relay arrives whole (docs/native/evidence/viewer-without-socket.md §The server lost, 2026-12-26).
# Exits 1 if it does not.
#   lab/viewer-shell/serve_checks.sh    root (iptables); series-server and loopback-relay built --release; node 22
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
FRAMES=8
T="$(mktemp -d -t servechecks.XXXXXX)"
source "$HERE/serve.sh"
RULE=(INPUT -p udp --dport "$SERVER_PORT" -j DROP)
SERVED=()
trap 'kill "${SERVED[@]}" 2>/dev/null || true; iptables -D "${RULE[@]}" 2>/dev/null || true; rm -rf "$T"' EXIT

OUT_ROOT="$T" NAME=served BYTES=65536 FRAMES=$FRAMES "$ROOT/lab/scripts/gen_live_cell_fixture.sh" >/dev/null
: >"$T/metadata.json"
LINK=scheme serve "$T/served/served.sbnd" "$T/metadata.json" "$T/host"
iptables -I "${RULE[@]}"
got=$(node "$ROOT/lab/page-whole/fill.mjs" "$(sed -n 's/^ws_url=//p' "$T/host/relay.out")" $FRAMES) || true
echo "fill with the server's UDP dropped: ${got:-nothing}"
grep -q 'over TCP' "$T/host/relay.log" && grep -q "\"frames\":$FRAMES" <<<"$got"
