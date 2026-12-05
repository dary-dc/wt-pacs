#!/usr/bin/env bash
# Serves an N-frame copy of the contract's grey-16 codestream; prints URL=...
set -euo pipefail
cd /home/user/wt-pacs
T=$1; N=$2
mkdir -p "$T/frames"
d="$(cat client/contract/frames/grey-16.xxh3)"
digs=""
for i in $(seq -f '%03g' 0 $((N-1))); do cp client/contract/frames/grey-16.j2c "$T/frames/$i.htj2k"; digs="$digs\"$d\","; done
cat >"$T/metadata.json" <<JSON
{"frameCount": $N, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
 "window": {"center": [30000], "width": [60000], "function": "LINEAR"},
 "digests": {"algorithm": "xxh3-64", "frames": [${digs%,}]}}
JSON
target/release/pack-series --metadata "$T/metadata.json" --frames "$T/frames" --output "$T/s.sbnd" >/dev/null
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout $T/key.pem -out $T/cert.pem -days 2 -nodes -subj /CN=localhost -addext subjectAltName=DNS:localhost,IP:127.0.0.1 2>/dev/null
H=$(openssl x509 -in $T/cert.pem -outform DER | openssl dgst -sha256 -r | cut -d' ' -f1)
P=$(python3 -c 'import socket;s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.bind(("127.0.0.1",0));print(s.getsockname()[1])')
target/release/series-server --port $P --bind 127.0.0.1 --series $T/s.sbnd --cert-pem $T/cert.pem --key-pem $T/key.pem > $T/server.log 2>&1 &
sleep 1
node -e 'const b=require("fs").readFileSync(process.argv[1]);const o=16+12*b.readUInt32LE(12);process.stdout.write(b.subarray(o,o+b.readUInt32LE(8)))' $T/s.sbnd > $T/m.json
echo "{\"wt_url\":\"https://127.0.0.1:$P/\",\"cert_sha256\":\"$H\",\"client\":\"ts\"}" > $T/t.json
python3 server/dev-server.py --port 0 --metadata $T/m.json --transport $T/t.json > $T/http.log 2>&1 &
sleep 1
echo URL=http://127.0.0.1:$(sed -n 's/^port=\([0-9]*\).*/\1/p' $T/http.log)/
