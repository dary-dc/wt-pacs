#!/usr/bin/env bash
# A GitHub ubuntu-24.04 runner made ready for the run: the kernel's bbr, unprivileged user namespaces, the pinned
# nginx checked serving a range of SERIES/series.bin over HTTP/2 from a network namespace on bbr, and the versions.
#
#   lab/htj2k-transports/runner-setup.sh SERIES     SERIES: fixture.sh's OUT
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SERIES="$(cd "${1:?usage: runner-setup.sh SERIES}" && pwd)"

sudo modprobe tcp_bbr
sudo sysctl -q -w kernel.apparmor_restrict_unprivileged_userns=0
"$HERE/nginx.sh" fetch

T="$(mktemp -d)"
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$T/key.pem" -out "$T/cert.pem" -days 1 \
  -nodes -subj /CN=localhost -addext subjectAltName=IP:127.0.0.1 2>/dev/null
PORT=8443 CERT="$T/cert.pem" KEY="$T/key.pem" SERIES="$SERIES" RUN="$T/run" unshare -rn bash -euo pipefail -c '
  ip link set lo up
  echo bbr >/proc/sys/net/ipv4/tcp_congestion_control
  echo 16384 >/proc/sys/net/ipv4/tcp_notsent_lowat
  echo "namespace: $(cat /proc/sys/net/ipv4/tcp_congestion_control), tcp_notsent_lowat $(cat /proc/sys/net/ipv4/tcp_notsent_lowat)"
  "$0" run & nginx=$!
  for _ in $(seq 50); do curl -sk -o /dev/null https://127.0.0.1:$PORT/ && break; sleep 0.1; done
  got=$(curl -sk --http2 -r 0-99 -o "$RUN/head" -w "%{http_code} %{size_download} HTTP/%{http_version}" https://127.0.0.1:$PORT/series.bin)
  kill $nginx
  cmp -s "$RUN/head" <(head -c 100 "$SERIES/series.bin") || { echo "nginx: $got, not series.bin'"'"'s first 100 B" >&2; exit 1; }
  [[ $got == "206 100 HTTP/2" ]] || { echo "nginx: $got, not 206 100 HTTP/2" >&2; exit 1; }
  echo "nginx: bytes 0-99 of series.bin, $got"
' "$HERE/nginx.sh"
rm -rf "$T"

uname -r; nproc; free -g | sed -n 2p
rustc --version; node --version; python3.11 --version; openssl version
echo "chrome: $(readlink -f "$(command -v google-chrome)") $(google-chrome --version)"
