#!/usr/bin/env bash
# probe-page.sh <seconds>: the app shell probe's page on TCP 4434 under the deploy's certificate. docs/design/lab-host.md §5
set -euo pipefail
secs=${1:?probe-page.sh <seconds>}
[[ "$secs" =~ ^[0-9]+$ ]] && (( secs >= 1 && secs <= 3000 )) || { echo "probe-page.sh: seconds, 1 to 3000"; exit 2; }
if ss -Htln 'sport = :4434' | grep -q .; then echo "probe-page.sh: 4434 is taken (ceiling.sh, h3.sh?)"; exit 3; fi
tls=$(sed -n 's/^TLS_DIR=//p' "$LAB_SRC/deploy/.env")
# The key is the server's user's, 0600: read as root through the deploy's image into a pipe, never onto disk.
tls_file() { docker run --rm -v "$tls:/tls:ro" --entrypoint cat wt-pacs-web "/tls/$1"; }
echo "serving ${secs} s from $(date -u +%FT%TZ)"
python3 "$(dirname "$0")/../devices/app-shell-probe/serve.py" --bind 0.0.0.0 --port 4434 --for "$secs" \
  --cert <(tls_file cert.pem) --key <(tls_file key.pem)
echo "ended $(date -u +%FT%TZ)"
