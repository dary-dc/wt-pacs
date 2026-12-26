#!/usr/bin/env bash
# A throwaway CA and one P-256 leaf of 10 days (serverCertificateHashes takes at most 14) for both servers:
#   certs.sh DIR   writes ca.pem, ca.der, leaf.pem, leaf.key and hash.txt (the leaf's SHA-256, base64)
set -euo pipefail
D=$1
mkdir -p "$D"
openssl req -x509 -sha256 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 10 -subj "/CN=probe CA" \
  -addext basicConstraints=critical,CA:true -addext keyUsage=critical,keyCertSign -keyout "$D/ca.key" -out "$D/ca.pem" 2>/dev/null
openssl req -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -subj "/CN=probe-host.test" -keyout "$D/leaf.key" -out "$D/leaf.csr" 2>/dev/null
printf "subjectAltName=DNS:probe-host.test,DNS:localhost,IP:127.0.0.1,IP:10.0.2.2\nextendedKeyUsage=serverAuth\nkeyUsage=critical,digitalSignature\n" >"$D/leaf.ext"
openssl x509 -req -sha256 -in "$D/leaf.csr" -CA "$D/ca.pem" -CAkey "$D/ca.key" -CAcreateserial -days 10 -extfile "$D/leaf.ext" \
  -out "$D/leaf.pem" 2>/dev/null
openssl x509 -in "$D/ca.pem" -outform der -out "$D/ca.der"
openssl x509 -in "$D/leaf.pem" -outform der | openssl dgst -sha256 -binary | base64 >"$D/hash.txt"
