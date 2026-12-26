#!/usr/bin/env bash
# The relay's own checks of docs/app/evidence/page-whole-android.md §Protocol, on this host, rows to
# OUT/relay-checks.jsonl: the key at its door; a fill over QUIC, then 40 s quiet and one more ask on that session; a
# fill, then the server's UDP dropped and the page's socket closed by the relay unasked; a fill with the server's UDP
# dropped, three times (the later ones remember), then passed (QUIC again); one handshake past the deadline (the server
# paused across it), the next session over QUIC; the web's roots refusing the lab's certificate.
# Exits 1 if any check fails.
#   lab/page-whole/relay_checks.sh OUT    root (iptables); series-server and loopback-relay built --release; node 22
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
source client/contract/browser_env.sh
OUT="$(realpath -m "$1")"
mkdir -p "$OUT"
BIN="${CARGO_TARGET_DIR:-target}/release"
T="$(mktemp -d -t pagewhole.XXXXXX)"
FRAMES=64
SPORT=$((30000 + RANDOM % 10000))
RULE=(INPUT -p udp --dport "$SPORT" -j DROP)
PIDS=()
trap 'kill -CONT "${PIDS[@]}" 2>/dev/null; kill "${PIDS[@]}" 2>/dev/null || true; iptables -D "${RULE[@]}" 2>/dev/null || true' EXIT
failed=0

OUT_ROOT="$T" NAME=relay BYTES=262144 FRAMES=$FRAMES lab/scripts/gen_live_cell_fixture.sh >/dev/null
make_test_cert "$T"
"$BIN/series-server" --port "$SPORT" --series "$T/relay/relay.sbnd" --raw-quic --websocket \
  --cert-pem "$T/cert.pem" --key-pem "$T/key.pem" > "$OUT/server.log" 2>&1 &
SERVER=$!
PIDS+=($SERVER)
until grep -q '^cert_sha256=' "$OUT/server.log"; do sleep 0.2; done

# Starts a relay (its arguments after --server), sets URL to the ws_url it prints; its log is OUT/relay-$1.log.
relay() {
  local name=$1; shift
  "$BIN/loopback-relay" --server "https://127.0.0.1:$SPORT/" "$@" > "$T/$name.out" 2> "$OUT/relay-$name.log" &
  PIDS+=($!)
  until grep -q '^ws_url=' "$T/$name.out"; do sleep 0.1; done
  URL=$(sed -n 's/^ws_url=//p' "$T/$name.out")
}

# fill.mjs's one line, or {} when it printed none; its exit is the check's to judge.
fill() {
  local got
  got=$(node lab/page-whole/fill.mjs "$@") || true
  echo "${got:-"{}"}"
}

row() {
  echo "{\"check\": \"$1\", \"pass\": $2, \"got\": $3}" | tee -a "$OUT/relay-checks.jsonl"
  [[ $2 == true ]] || failed=1
}

status() {
  curl -s --noproxy '*' -o /dev/null -w '%{http_code}' --max-time 3 -H 'Connection: Upgrade' -H 'Upgrade: websocket' \
    -H 'Sec-WebSocket-Version: 13' -H 'Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==' "${1/ws:/http:}" || true
}

relay pinned --cert-sha256 "$CERT_HASH"
base=${URL%%\?*}
for door in "none $base" "wrong ${base}?key=0" "right $URL"; do
  set -- $door
  got=$(status "$2")
  [[ $1 == right ]] && want=101 || want=403
  row "key-$1" "$([[ $got == "$want" ]] && echo true || echo false)" "\"$got\""
done

quic=$(fill "$URL" $FRAMES 40)
# Past quinn's 30 s idle timeout, the server's and the relay's: the session holds only if one side pings.
row quiet-session-held "$(grep -q '"again_ms"' <<<"$quic" && echo true || echo false)" "$quic"
row fill-over-quic "$(grep -q "\"frames\":$FRAMES" <<<"$quic" && ! grep -q 'over TCP' "$OUT/relay-pinned.log" && echo true || echo false)" "$quic"
sha=$(python3 -I -c 'import json, sys; print(json.loads(sys.argv[1]).get("sha256"))' "$quic")

relay lost --cert-sha256 "$CERT_HASH"
UNTIL_CLOSED_S=90 node lab/page-whole/fill.mjs "$URL" $FRAMES > "$T/lost.json" &
until grep -q "to the page: frame $((FRAMES - 1))" "$OUT/relay-lost.log"; do sleep 0.1; done
iptables -I "${RULE[@]}"
wait $! || true
lost=$(cat "$T/lost.json")
# quinn's 30 s idle timeout after the last packet heard ends the connection, and with it the page's socket: about 45 s here,
# the server's retransmits still reaching the relay (page-whole-android.md §The return's fix).
row lost-ends-the-session "$(grep -q '"closed_ms"' <<<"$lost" && grep -q 'connection lost: timed out' "$OUT/relay-lost.log" && echo true || echo false)" "${lost:-"{}"}"

relay dropped --cert-sha256 "$CERT_HASH"
for n in 1 2 3; do
  # The third starts after the second's QUIC dial beside it has gone unanswered: that keeps the memory.
  [[ $n == 3 ]] && sleep 2
  got=$(fill "$URL" $FRAMES)
  first=$(python3 -I -c 'import json, sys; print(json.loads(sys.argv[1]).get("first_ms", 99999))' "$got")
  # The first dial waits out the deadline; the later ones are remembered and go straight to TCP.
  bound=$([[ $n == 1 ]] && echo 3000 || echo 900)
  row "udp-dropped-$n" "$([[ $got == *"$sha"* && $first -lt $bound ]] && echo true || echo false)" "$got"
done
asked=$(grep -c 'no QUIC answer' "$OUT/relay-dropped.log" || true)
row udp-dropped-asked-once "$([[ $asked == 1 ]] && echo true || echo false)" "$asked"
iptables -D "${RULE[@]}"
# The dial beside the fourth session (or the third's, if its retransmit lands after the rule went) sends the fifth over QUIC.
fill "$URL" $FRAMES >/dev/null
tcp=$(grep -c "over the server's WebSocket" "$OUT/relay-dropped.log" || true)
got=$(fill "$URL" $FRAMES)
after=$(grep -c "over the server's WebSocket" "$OUT/relay-dropped.log" || true)
row udp-passed-back-to-quic "$([[ $got == *"$sha"* && $after == "$tcp" ]] && echo true || echo false)" "$got"

relay slow --cert-sha256 "$CERT_HASH"
# Paused, the server holds the dial's packets unread past the deadline; resumed at the miss, it answers the dial beside it.
kill -STOP "$SERVER"
fill "$URL" $FRAMES > "$T/slow.json" &
until grep -q 'no QUIC answer' "$OUT/relay-slow.log"; do sleep 0.1; done
kill -CONT "$SERVER"
wait $! || true
for _ in $(seq 50); do grep -q 'QUIC answered beside it' "$OUT/relay-slow.log" && break; sleep 0.1; done
got=$(fill "$URL" $FRAMES)
tcp=$(grep -c "over the server's WebSocket" "$OUT/relay-slow.log" || true)
row slow-handshake-next-over-quic "$([[ $(cat "$T/slow.json") == *"$sha"* && $got == *"$sha"* && $tcp == 1 ]] && echo true || echo false)" "$got"

relay roots
got=$(fill "$URL" $FRAMES)
refused=$(grep -c 'UnknownIssuer' "$OUT/relay-roots.log" || true)
row roots-refuse-the-lab-certificate "$([[ $got != *sha256* && $refused -ge 1 ]] && echo true || echo false)" "$got"
exit $failed
