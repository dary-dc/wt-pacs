#!/usr/bin/env bash
# One run of switch-client across an emulated network change: the client's namespace reaches the server's over link
# a; once the first frame is whole, a's address (and so its routes) goes, and once an ask is owed the default route
# comes back over link b.
#   emulate.sh OUT_DIR [switch-client args...]   e.g. emulate.sh /tmp/run1 --mode migrate --ask pace --frames 0-63
#   FRAMES=64 FRAME_KIB=256   the synthetic series;  BIN=target/debug   where series-server and switch-client are
#   B_LATE=0   seconds b stays dark at the server's end after the switch; then an address added on b
# Root, iproute2 and openssl; the namespaces are named sw-cli and sw-srv and removed on exit.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
shift
BIN="$(cd "$ROOT" && cd "${BIN:-target/debug}" && pwd)"
FRAMES="${FRAMES:-64}"
FRAME_KIB="${FRAME_KIB:-256}"
B_LATE="${B_LATE:-0}"
SERVER=10.9.0.1

cleanup() {
  [[ -n "${SERVER_PID:-}" ]] && kill "$SERVER_PID" 2>/dev/null || true
  ip netns del sw-cli 2>/dev/null || true
  ip netns del sw-srv 2>/dev/null || true
}
trap cleanup EXIT
cleanup

ip netns add sw-cli
ip netns add sw-srv
ip link add wa netns sw-cli type veth peer name sa netns sw-srv
ip link add wb netns sw-cli type veth peer name sb netns sw-srv
ip -n sw-srv addr add "$SERVER/32" dev lo
ip -n sw-srv addr add 10.1.0.1/24 dev sa
ip -n sw-srv addr add 10.2.0.1/24 dev sb
ip -n sw-cli addr add 10.1.0.2/24 dev wa
ip -n sw-cli addr add 10.2.0.2/24 dev wb
for dev in lo sa sb; do ip -n sw-srv link set "$dev" up; done
for dev in lo wa wb; do ip -n sw-cli link set "$dev" up; done
ip -n sw-cli route add default via 10.1.0.1 dev wa

mkdir -p "$OUT/series/frames"
echo "{\"frameCount\": $FRAMES}" >"$OUT/series/metadata.json"
for ((i = 0; i < FRAMES; i++)); do
  head -c "$((FRAME_KIB * 1024))" /dev/urandom >"$OUT/series/frames/$(printf %03d "$i").htj2k"
done
"$BIN/pack-series" --metadata "$OUT/series/metadata.json" --frames "$OUT/series/frames" --output "$OUT/series/s.sbnd" >/dev/null
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$OUT/key.pem" -out "$OUT/cert.pem" \
  -days 10 -nodes -subj /CN=localhost -addext "subjectAltName=IP:$SERVER" 2>/dev/null
HASH="$(openssl x509 -in "$OUT/cert.pem" -outform DER | openssl dgst -sha256 | awk '{print $2}')"

ip netns exec sw-srv "$BIN/series-server" --series "$OUT/series/s.sbnd" --bind "$SERVER" --port 4433 --raw-quic \
  --cert-pem "$OUT/cert.pem" --key-pem "$OUT/key.pem" >"$OUT/server.log" 2>&1 &
SERVER_PID=$!
until grep -q cert_sha256= "$OUT/server.log"; do sleep 0.1; done

ip netns exec sw-cli "$BIN/switch-client" --url "https://$SERVER:4433/" --cert-sha256 "$HASH" \
  --rows "$OUT/rows.tsv" "$@" 2>"$OUT/client.log" &
CLIENT_PID=$!
owed() {
  awk -F'\t' '$2 == "ask" { a[$3] } $2 == "fill" { f = 1 } $2 == "last_byte" { w[$3] }
    END { for (k in a) if (!(k in w)) exit 0; exit !f }' "$OUT/rows.tsv"
}
until grep -q "	last_byte	" "$OUT/rows.tsv" 2>/dev/null; do sleep 0.01; done
ip -n sw-cli addr del 10.1.0.2/24 dev wa
until owed; do sleep 0.01; done
if ((B_LATE > 0)); then ip -n sw-srv link set sb down; fi
ip -n sw-cli route add default via 10.2.0.1 dev wb
if ((B_LATE > 0)); then
  sleep "$B_LATE"
  ip -n sw-srv link set sb up
  ip -n sw-cli addr add 10.2.0.3/24 dev wb
fi
wait "$CLIENT_PID" && echo "ok: $OUT/rows.tsv" || { echo "failed: $OUT/client.log" >&2; exit 1; }
