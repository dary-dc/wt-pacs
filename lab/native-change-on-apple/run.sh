#!/usr/bin/env bash
# The whole run on a macOS runner (arguments go to drive.py): the SDK's own word on multipath, the interfaces, then
# switch-client's rounds across a deleted feth address. Writes run/. docs/transport/evidence/native-change-on-apple.md
set -euo pipefail
SERVER=10.77.0.1
cd "$(dirname "$0")/../.."
RUN=lab/native-change-on-apple/run
BIN=target/release
rm -rf "$RUN" && mkdir -p "$RUN/series/frames"
OPENSSL=openssl
command -v brew >/dev/null && [[ -x "$(brew --prefix openssl@3 2>/dev/null)/bin/openssl" ]] && OPENSSL="$(brew --prefix openssl@3)/bin/openssl"

{
  for sdk in macosx iphoneos; do
    root="$(xcrun --sdk "$sdk" --show-sdk-path)"
    echo "=== $sdk $(xcrun --sdk "$sdk" --show-sdk-version)"
    grep -n -B3 -A3 -i multipath "$root/System/Library/Frameworks/Network.framework/Headers/parameters.h" || true
    grep -n -B2 -A2 'multipathServiceType' "$root/System/Library/Frameworks/Foundation.framework/Headers/NSURLSession.h" || true
  done
} > "$RUN/headers.txt" 2>&1

swiftc -O lab/native-change-on-apple/monitor.swift -o "$RUN/path-monitor"
sudo ifconfig lo0 alias "$SERVER"
sudo ifconfig feth0 create
sudo ifconfig feth1 create
sudo ifconfig feth0 peer feth1
sudo ifconfig feth0 inet 10.78.0.2/24 up
sudo ifconfig feth1 inet 10.78.1.2/24 up
{
  sw_vers; uname -m
  for i in lo0 feth0 feth1; do ifconfig "$i"; done
  route -n get "$SERVER" | grep -E 'interface|destination'
  for src in 10.78.0.2 10.78.1.2; do route -n get "$src" | grep -E 'interface|destination'; done
  echo "--- a datagram each way between each source and $SERVER"
  if ! python3 lab/native-change-on-apple/round_trip.py "$SERVER" 10.78.0.2 10.78.1.2; then
    echo "--- no answer: each source's host route put on lo0"
    for src in 10.78.0.2 10.78.1.2; do sudo route -n add -host "$src" -interface lo0; route -n get "$src" | grep interface; done
    python3 lab/native-change-on-apple/round_trip.py "$SERVER" 10.78.0.2 10.78.1.2
  fi
  echo "--- route -n monitor into a file, an alias added and removed on lo0, then killed: lines here were written at once"
  route -n monitor > "$RUN/route-check.txt" 2>&1 & R=$!; sleep 1
  sudo ifconfig lo0 alias 10.77.0.9; sleep 0.5; sudo ifconfig lo0 -alias 10.77.0.9; sleep 1; kill $R
  grep -c . "$RUN/route-check.txt" || true; grep -E '^RTM_' "$RUN/route-check.txt" || true
  echo "--- the path monitor, 3 s"
  "$RUN/path-monitor" & M=$!; sleep 3; kill $M
} > "$RUN/where.txt" 2>&1
cat "$RUN/where.txt"

for ((i = 0; i < 64; i++)); do head -c $((128 * 1024)) /dev/urandom > "$RUN/series/frames/$(printf %03d "$i").htj2k"; done
echo '{"frameCount": 64}' > "$RUN/series/metadata.json"
"$BIN/pack-series" --metadata "$RUN/series/metadata.json" --frames "$RUN/series/frames" --output "$RUN/series/s.sbnd" >/dev/null
"$OPENSSL" req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$RUN/key.pem" -out "$RUN/cert.pem" \
  -days 10 -nodes -subj /CN=localhost -addext "subjectAltName=IP:$SERVER" 2>/dev/null
HASH="$("$OPENSSL" x509 -in "$RUN/cert.pem" -outform DER | "$OPENSSL" dgst -sha256 | awk '{print $NF}')"
"$BIN/series-server" --series "$RUN/series/s.sbnd" --bind "$SERVER" --port 4433 --raw-quic \
  --cert-pem "$RUN/cert.pem" --key-pem "$RUN/key.pem" > "$RUN/server.log" 2>&1 &
SERVER_PID=$!
trap 'kill $SERVER_PID 2>/dev/null || true' EXIT
for _ in $(seq 100); do grep -q cert_sha256= "$RUN/server.log" && break; sleep 0.1; done

python3 lab/native-change-on-apple/drive.py --out "$RUN" --url "https://$SERVER:4433/" --cert-sha256 "$HASH" \
  --client "$BIN/switch-client" --monitor "$RUN/path-monitor" "$@"
python3 lab/native-change-on-apple/rounds.py "$RUN" | tee "$RUN/rounds.tsv"
