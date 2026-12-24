#!/usr/bin/env bash
# The report's memory on the real page: a 3-frame grey series, ?telemetry=1, the fill's send, then a hide 25 s later.
set -euo pipefail
ROOT=/home/user/wt-pacs; cd "$ROOT"
T="$(mktemp -d)"; trap 'kill $(jobs -p) 2>/dev/null; rm -rf "$T"' EXIT
mkdir "$T/frames"; for i in 000 001 002; do cp client/contract/frames/grey-16.j2c "$T/frames/$i.htj2k"; done
d="$(cat client/contract/frames/grey-16.xxh3)"
cat >"$T/metadata.json" <<JSON
{"frameCount": 3, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT", "width": 160, "height": 160, "bitsStored": 16,
 "window": {"center": [30000], "width": [60000], "function": "LINEAR"},
 "digests": {"algorithm": "xxh3-64", "frames": ["$d", "$d", "$d"]}}
JSON
target/release/pack-series --metadata "$T/metadata.json" --frames "$T/frames" --output "$T/grey.sbnd" >/dev/null
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout $T/k.pem -out $T/c.pem -days 2 -nodes -subj /CN=localhost -addext subjectAltName=DNS:localhost,IP:127.0.0.1 2>/dev/null
hash=$(openssl x509 -in $T/c.pem -outform DER | openssl dgst -sha256 -r | cut -d' ' -f1)
target/release/series-server --port 47431 --bind 127.0.0.1 --series $T/grey.sbnd --cert-pem $T/c.pem --key-pem $T/k.pem > $T/s.log 2>&1 &
sleep 2
python3 -c "import json,sys;b=open('$T/grey.sbnd','rb').read();import struct;n=struct.unpack_from('<I',b,12)[0];L=struct.unpack_from('<I',b,8)[0];o=16+12*n;open('$T/meta.json','w').write(b[o:o+L].decode())"
echo "{\"wt_url\":\"https://127.0.0.1:47431/\",\"cert_sha256\":\"$hash\",\"client\":\"ts\"}" > $T/tr.json
python3 server/dev-server.py --port 47432 --metadata $T/meta.json --transport $T/tr.json --visit-reports $T/visits.log > $T/h.log 2>&1 &
sleep 2
node "$(dirname "$0")/${PAGE:-page.mjs}" http://127.0.0.1:47432/
