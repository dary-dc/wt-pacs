#!/usr/bin/env bash
# README §Demo's pair, from any state: the certificate first, then the optimal-quality series and its exact series from
# one server on 4433 under --root, each by its id's bytes in hex as scripts/series-root.sh lays them, and the static host
# on 8765, until Ctrl-C or until one of them stops. client/viewer/demo-check.mjs runs it too.
#   scripts/demo-pair.sh DIR ID      DIR as scripts/demo-series.sh wrote it; ID an optimal-quality series in it
#   DIAL=ADDR             the address the page dials the server at (default 127.0.0.1); a phone's: the laptop's
#   DIAL_PORTS="P"        the port it dials it at (default 4433), when a relay stands between; a second word is ignored
#   BIND=ADDR             the static host's address (default 127.0.0.1), the laptop's toward a phone without adb
#   OPENSSL=...           as server/scripts/gen_dev_cert.sh takes it
set -euo pipefail
cd "$(dirname "$0")/.."
DIR=${1:?usage: scripts/demo-pair.sh DIR ID}
ID=${2:?usage: scripts/demo-pair.sh DIR ID}
EXACT=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["exactSeries"])' "$DIR/$ID.metadata.json")
read -r TO_PORT _ <<<"${DIAL_PORTS:-4433}"
SERVER="${CARGO_TARGET_DIR:-target}/release/series-server"
[[ -x "$SERVER" ]] || { echo "no $SERVER: cargo build --release -p series-server" >&2; exit 1; }
for f in "$DIR/$ID.sbnd" "$DIR/$EXACT.sbnd" "$DIR/$EXACT.metadata.json"; do [[ -f "$f" ]] || { echo "no $f" >&2; exit 1; }; done

pkill -f 'release/series-server --port 4433 ' || true
pkill -f 'server/dev-server.py --port 8765 ' || true
./server/scripts/gen_dev_cert.sh --if-needed
RUN=target/demo-pair
rm -rf "$RUN/root" && mkdir -p "$RUN/root/id"
python3 - "$RUN" "${DIAL:-127.0.0.1}" "$TO_PORT" "$(cd "$DIR" && pwd)" "$ID" "$EXACT" <<'PY'
import json, os, sys
run, dial, port, folder, *ids = sys.argv[1:]
cert = json.load(open("client/dev-transport.json"))["cert_sha256"]
for name, id in zip(("lossy", "exact"), ids):
    os.symlink(f"{folder}/{id}.sbnd", f"{run}/root/id/{id.encode().hex()}.sbnd")
    json.dump({"wt_url": f"https://{dial}:{port}/id/{id.encode().hex()}", "cert_sha256": cert}, open(f"{run}/{name}-transport.json", "w"))
PY

trap 'trap - EXIT; kill $(jobs -p) 2>/dev/null; wait' EXIT INT TERM
serve=(--cert-pem server/dev-cert/cert.pem --key-pem server/dev-cert/key.pem)
# A page on another host than the dialled one is refused unless listed, and a list replaces that default: docs/WIRE.md.
if [[ "${DIAL:-127.0.0.1}" != "${BIND:-127.0.0.1}" ]]; then
  for page in "http://${BIND:-127.0.0.1}:8765" http://127.0.0.1:8765 http://localhost:8765; do serve+=(--allow-origin "$page"); done
fi
"$SERVER" --port 4433 --root "$RUN/root" "${serve[@]}" >"$RUN/server.log" 2>&1 &
python3 server/dev-server.py --port 8765 --bind "${BIND:-127.0.0.1}" --metadata "$DIR/$ID.metadata.json" \
  --transport "$RUN/lossy-transport.json" \
  --exact-metadata "$DIR/$EXACT.metadata.json" --exact-transport "$RUN/exact-transport.json" >"$RUN/host.log" 2>&1 &
until grep -q transport= "$RUN/server.log" && grep -q port=8765 "$RUN/host.log"; do
  [[ $(jobs -pr | wc -l) -eq 2 ]] || { tail -n 5 "$RUN"/*.log >&2; exit 1; }
  sleep 0.1
done
echo "demo pair ready: $ID and $EXACT, the page at http://${BIND:-127.0.0.1}:8765/?overlay=1 (logs in $RUN/)"
wait -n
tail -n 5 "$RUN"/*.log >&2
exit 1
