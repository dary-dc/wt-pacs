#!/usr/bin/env bash
# run.sh TREE LABEL: demo-pair.sh with DIAL=127.0.0.2 from TREE; Chromium WT from three page origins; raw WS upgrades against a 4435 twin with --websocket
set -uo pipefail
TREE=$1; LABEL=$2; HERE=$(cd "$(dirname "$0")" && pwd)
cd "$TREE"; T=$(mktemp -d)
cp fixtures/us_cine_smoke/us_cine_smoke.sbnd "$T/smoke.sbnd"; cp fixtures/us_cine_smoke/us_cine_smoke.sbnd "$T/smoke-q8.sbnd"
echo '{"frameCount": 3, "seriesLabel": "exact"}' >"$T/smoke.metadata.json"
echo '{"frameCount": 3, "seriesLabel": "lossy", "exactSeries": "smoke"}' >"$T/smoke-q8.metadata.json"
DIAL=127.0.0.2 scripts/demo-pair.sh "$T" smoke-q8 >"$T/out" 2>&1 & pair=$!
for _ in $(seq 300); do grep -q 'demo pair ready' "$T/out" && break; sleep 0.1; done
args=$(pgrep -af 'series-server --port 4433 ' | cut -d' ' -f3- | sed 's/--port 4433/--port 4435/')
echo "== $LABEL $(git rev-parse --short HEAD) $(git status --porcelain scripts | tr '\n' ' ')"
echo "server args: $args"
target/release/series-server $args --websocket >"$T/ws.log" 2>&1 & ws=$!
sleep 1.5
HASH=$(python3 -c 'import json;print(json.load(open("client/dev-transport.json"))["cert_sha256"])')
NODE_PATH=$(npm root -g) node "$HERE/wt.cjs" "$HASH" 127.0.0.2
for origin in http://127.0.0.1:8765 http://localhost:8765 http://127.0.0.2:8765 https://evil.example; do
  code=$(python3 - "$origin" <<'PY'
import socket, ssl, sys
c = ssl.create_default_context(); c.check_hostname = False; c.verify_mode = ssl.CERT_NONE
s = c.wrap_socket(socket.create_connection(("127.0.0.2", 4435)), server_hostname="127.0.0.2")
s.sendall(f"GET / HTTP/1.1\r\nHost: 127.0.0.2:4435\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\nSec-WebSocket-Version: 13\r\nOrigin: {sys.argv[1]}\r\n\r\n".encode())
print(s.recv(200).split(b"\r\n")[0].decode())
PY
)
  echo "ws upgrade Host 127.0.0.2:4435 Origin $origin -> $code"
done
echo "refusals logged: lossy $(grep -c refused "$TREE/target/demo-pair/lossy.log") exact $(grep -c refused "$TREE/target/demo-pair/exact.log") ws-twin $(grep -c refused "$T/ws.log")"
grep -h refused "$TREE/target/demo-pair/lossy.log" "$T/ws.log" | sed 's/\x1b\[[0-9;]*m//g' | head -3
kill $ws $pair; wait 2>/dev/null; rm -rf "$T"
