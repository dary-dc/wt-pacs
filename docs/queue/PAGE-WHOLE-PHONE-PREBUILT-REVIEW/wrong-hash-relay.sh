#!/usr/bin/env bash
# The relay started with another server's hash must refuse the server, over QUIC and TCP; the right hash as control.
set -u
R=${R:?a work tree at f5e9c9d84, its series-server and loopback-relay built}; B=$R/target/release; W=$(mktemp -d); cd "$W"
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout key.pem -out cert.pem -days 2 -nodes -subj '/CN=localhost' \
  -addext 'basicConstraints=critical,CA:FALSE' -addext 'keyUsage=critical,digitalSignature' -addext 'extendedKeyUsage=serverAuth' \
  -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1' 2>/dev/null
"$B/series-server" --port 4433 --series "$R/fixtures/us_cine_smoke/us_cine_smoke.sbnd" --raw-quic --websocket --cert-pem cert.pem --key-pem key.pem > server.out 2> server.log &
S=$!; until grep -q '^cert_sha256=' server.out; do sleep 0.2; done
right=$(sed -n 's/^cert_sha256=//p' server.out)
wrong=$(openssl rand -hex 32)
for arm in wrong right; do
  h=${!arm}
  "$B/loopback-relay" --listen 127.0.0.1:0 --server https://127.0.0.1:4433/ --cert-sha256 "$h" > relay-$arm.out 2> relay-$arm.log &
  P=$!; until grep -q ws_url relay-$arm.out; do sleep 0.2; done
  url=$(grep -o 'ws://[^" ]*' relay-$arm.out | head -1)
  node -e 'const ws=new WebSocket(process.argv[1]);let n=0;ws.binaryType="arraybuffer";
ws.onopen=()=>console.log("open");ws.onmessage=e=>{n++};ws.onclose=e=>{console.log("close",e.code,"messages",n);process.exit(0)};
setTimeout(()=>{console.log("still open after 8 s, messages",n);process.exit(0)},8000)' "$url" > ws-$arm.txt 2>&1
  sleep 1; kill $P; wait $P 2>/dev/null
  echo "== $arm: $(cat ws-$arm.txt | tr '\n' ' ')"; grep -v '^$' relay-$arm.log | head -6
done
kill $S
