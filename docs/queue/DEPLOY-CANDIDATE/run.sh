# usage: run.sh ROOTFS [FLAG...]: the image's series-server under the image's own loader and libraries, args as
# server-start.sh's single-series exec plus BY-HAND.md start()'s, for 5 s; prints its banner lines
set -u
r=$1; shift; w=$(mktemp -d)
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout $w/k.pem -out $w/c.pem -days 10 -nodes -subj /CN=localhost \
  -addext "subjectAltName=DNS:localhost,IP:127.0.0.1" 2>/dev/null
L=$r/usr/lib/x86_64-linux-gnu
timeout 5 $L/ld-linux-x86-64.so.2 --library-path $L $r/usr/local/bin/series-server --series $r/studies/us_cine_smoke.sbnd \
  --cert-pem $w/c.pem --key-pem $w/k.pem --bind 127.0.0.1 --websocket "$@" 2>&1 | head -12
rm -rf $w
