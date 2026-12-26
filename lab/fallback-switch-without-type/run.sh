#!/usr/bin/env bash
# On a macOS runner: a root the System keychain trusts, the release's downloader beside this branch's, then safari.mjs. Writes run/.
# docs/transport/evidence/websocket-fallback.md §Where the browser names no network
set -euo pipefail
RELEASE=f238db91127b6114815881c1b19d0dd34ed977b0
cd "$(dirname "$0")/../.."
HERE=lab/fallback-switch-without-type
RUN=$HERE/run
rm -rf "$RUN" && mkdir -p "$RUN"
OPENSSL=openssl
command -v brew >/dev/null && [[ -x "$(brew --prefix openssl@3 2>/dev/null)/bin/openssl" ]] && OPENSSL="$(brew --prefix openssl@3)/bin/openssl"
{
  sw_vers
  echo "Safari $(defaults read /Applications/Safari.app/Contents/Info CFBundleShortVersionString) ($(defaults read /Applications/Safari.app/Contents/Info CFBundleVersion))"
  uname -m
  echo "branch $(git rev-parse HEAD), release $RELEASE"
} | tee "$RUN/where.txt"

"$OPENSSL" ecparam -name prime256v1 -genkey -noout | "$OPENSSL" pkcs8 -topk8 -nocrypt -out "$RUN/ca.key"
"$OPENSSL" req -x509 -new -key "$RUN/ca.key" -sha256 -days 10 -subj "/CN=fallback-switch root" -out "$RUN/ca.pem" \
  -extensions v3_ca -config <(printf '[req]\ndistinguished_name=dn\n[dn]\n[v3_ca]\nbasicConstraints=critical,CA:TRUE\nkeyUsage=critical,keyCertSign,cRLSign\nsubjectKeyIdentifier=hash\n')
"$OPENSSL" ecparam -name prime256v1 -genkey -noout | "$OPENSSL" pkcs8 -topk8 -nocrypt -out "$RUN/leaf.key"
"$OPENSSL" req -new -key "$RUN/leaf.key" -subj "/CN=localhost" -out "$RUN/leaf.csr"
"$OPENSSL" x509 -req -in "$RUN/leaf.csr" -CA "$RUN/ca.pem" -CAkey "$RUN/ca.key" -CAcreateserial -sha256 -days 10 \
  -out "$RUN/leaf.pem" -extfile <(printf 'basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\nsubjectAltName=IP:127.0.0.1,DNS:localhost\n')
sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain "$RUN/ca.pem"

# The release's page: this tree with the release's downloader, the one file this branch changes in the product.
git fetch -q --depth=1 origin "$RELEASE"
mkdir -p "$RUN/release"
rsync -a --exclude rows/ --exclude run/ client server lab "$RUN/release/"
git show "$RELEASE:client/transport/downloader.js" > "$RUN/release/client/transport/downloader.js"

sudo safaridriver --enable
node "$HERE/safari.mjs" "$RUN" "$@"
