#!/usr/bin/env bash
# The measurement's hosts, until Ctrl-C: docs/client/evidence/nearby-small-window.md §Protocol
#   8765 the optimal-quality series ID and its exact series, WebTransport and WebSocket, loopback
#   8766 the exact series alone, WebTransport and WebSocket, loopback
#   8767 the pair of 8765 through lab/scripts/link_impair.py with LINK (default "--rate-kbit 4000 --delay-ms 20"), WebTransport
#   8768 the exact series of 8766 through the same link, WebTransport
#
#   lab/viewer/small-window/serve.sh DIR ID     DIR as scripts/demo-series.sh wrote it
set -euo pipefail
cd "$(dirname "$0")/../../.."
DIR=${1:?usage: serve.sh DIR ID}
ID=${2:?usage: serve.sh DIR ID}
EXACT=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["exactSeries"])' "$DIR/$ID.metadata.json")
RUN=target/small-window
mkdir -p "$RUN"
./server/scripts/gen_dev_cert.sh --if-needed
cert=$(python3 -c 'import json; print(json.load(open("client/dev-transport.json"))["cert_sha256"])')
file() { printf '{"wt_url": "https://127.0.0.1:%s/", "ws_url": "wss://127.0.0.1:%s/", "cert_sha256": "%s"}\n' "$2" "$2" "$cert" >"$RUN/$1.json"; }
file lossy 4433; file exact 4434; file alone 4435; file lossy-slow 5433; file exact-slow 5434; file alone-slow 5435

trap 'trap - EXIT; kill $(jobs -p) 2>/dev/null; wait' EXIT INT TERM
serve=(--cert-pem server/dev-cert/cert.pem --key-pem server/dev-cert/key.pem --websocket)
for page in 8765 8766 8767 8768; do serve+=(--allow-origin "http://127.0.0.1:$page"); done
target/release/series-server --port 4433 --series "$DIR/$ID.sbnd" "${serve[@]}" >"$RUN/lossy.log" 2>&1 &
target/release/series-server --port 4434 --series "$DIR/$EXACT.sbnd" "${serve[@]}" >"$RUN/exact.log" 2>&1 &
target/release/series-server --port 4435 --series "$DIR/$EXACT.sbnd" "${serve[@]}" >"$RUN/alone.log" 2>&1 &
# shellcheck disable=SC2086
python3 lab/scripts/link_impair.py --udp 5433:4433 --udp 5434:4434 --udp 5435:4435 ${LINK:---rate-kbit 4000 --delay-ms 20} >"$RUN/link.log" 2>&1 &
host() { python3 server/dev-server.py --port "$1" --metadata "$DIR/$2.metadata.json" --transport "$RUN/$3.json" "${@:4}" >"$RUN/host-$1.log" 2>&1 & }
host 8765 "$ID" lossy --exact-metadata "$DIR/$EXACT.metadata.json" --exact-transport "$RUN/exact.json"
host 8766 "$EXACT" alone
host 8767 "$ID" lossy-slow --exact-metadata "$DIR/$EXACT.metadata.json" --exact-transport "$RUN/exact-slow.json"
host 8768 "$EXACT" alone-slow
until grep -q READY "$RUN/link.log" && [[ $(grep -l transport= "$RUN"/{lossy,exact,alone}.log | wc -l) -eq 3 ]] && [[ $(grep -l port= "$RUN"/host-*.log | wc -l) -eq 4 ]]; do
  [[ $(jobs -pr | wc -l) -eq 8 ]] || { tail -n 5 "$RUN"/*.log >&2; exit 1; }
  sleep 0.2
done
echo "small-window hosts ready: 8765 $ID, 8766 $EXACT, 8767 $ID over the link, 8768 $EXACT over the link (logs in $RUN/)"
wait -n
tail -n 5 "$RUN"/*.log >&2
exit 1
