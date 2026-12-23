#!/bin/bash
# usage: check.sh LABEL — 8 cold_fill --arm raw runs back to back against a one-place server; prints failures
R=/tmp/claude-0/rev; D=$(mktemp -d); cd $D
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -keyout key.pem -out cert.pem -days 10 -subj /CN=localhost -addext "subjectAltName=DNS:localhost,IP:127.0.0.1" 2>/dev/null
HEX=$(openssl x509 -in cert.pem -outform der | sha256sum | cut -d' ' -f1)
PORT=$((20000 + RANDOM % 20000)); F=$R/fixtures/us_cine_smoke/us_cine_smoke.sbnd
$R/target/debug/series-server --series $F --port $PORT --bind 127.0.0.1 --raw-quic --max-sessions 1 --max-sessions-per-address 1 --cert-pem cert.pem --key-pem key.pem >server.log 2>&1 &
SP=$!; sleep 2; fail=0
for i in 1 2 3 4 5 6 7 8; do
  $R/target/debug/cold_fill --arm raw --url https://127.0.0.1:$PORT/ --cert-sha256 $HEX --bundle $F >out.$i 2>&1 || { fail=$((fail+1)); tail -1 out.$i; }
done
kill $SP; echo "$1: failed $fail/8"; head -c 300 out.1
