#!/bin/bash
# usage: e2e.sh E — series-server --websocket on us_cine_smoke, dev-server with a transport file naming ts; prints URL and SPKI
set -e; E=$1; cd /tmp/rv
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout $E/key.pem -out $E/cert.pem -days 2 -nodes -subj /CN=localhost -addext subjectAltName=DNS:localhost,IP:127.0.0.1 2>/dev/null
hash=$(openssl x509 -in $E/cert.pem -outform DER | openssl dgst -sha256 -r | cut -d' ' -f1)
spki=$(openssl x509 -in $E/cert.pem -pubkey -noout | openssl pkey -pubin -outform DER | openssl dgst -sha256 -binary | base64)
port=$(python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])')
./target/release/series-server --port $port --bind 127.0.0.1 --series $SBND --cert-pem $E/cert.pem --key-pem $E/key.pem --websocket --max-sessions-per-address 64 > $E/server.log 2>&1 &
echo $! > $E/pids
sleep 2
printf '{"wt_url": "https://127.0.0.1:%s/", "ws_url": "wss://127.0.0.1:%s/", "cert_sha256": "%s", "client": "ts"}\n' $port $port $hash > $E/transport.json
python3 server/dev-server.py --port 0 --metadata $META --transport $E/transport.json > $E/http.log 2>&1 &
echo $! >> $E/pids
sleep 2
echo "URL=$(grep -o 'port=[0-9]*' $E/http.log | head -1 | cut -d= -f2) SPKI=$spki"
