#!/usr/bin/env bash
# Claim: scripts/demo-pair.sh serves a pair whole from one server: the page's one transport file names the dialled
# address and port and the view's /id/ segment, none is served for the exact series, the server serves both under --root and admits the page at its bound
# address and its loopback ones when dialled at another host (a phone on the LAN, or over adb reverse), the static host
# serves both series' metadata, and stopping the starter stops both.
set -euo pipefail
cd "$(dirname "$0")/.."
cargo build -q --release -p series-server
T="$(mktemp -d)"
trap 'kill "${pair:-}" 2>/dev/null || true; rm -rf "$T"' EXIT
cp fixtures/us_cine_smoke/us_cine_smoke.sbnd "$T/smoke.sbnd"
cp fixtures/us_cine_smoke/us_cine_smoke.sbnd "$T/smoke-q8.sbnd"
echo '{"frameCount": 3, "seriesLabel": "exact"}' >"$T/smoke.metadata.json"
echo '{"frameCount": 3, "seriesLabel": "lossy", "exactSeries": "smoke"}' >"$T/smoke-q8.metadata.json"

BIND=127.0.0.2 DIAL=10.9.8.7 DIAL_PORTS="5433" scripts/demo-pair.sh "$T" smoke-q8 >"$T/out" 2>&1 &
pair=$!
for _ in $(seq 300); do grep -q 'demo pair ready' "$T/out" && break; kill -0 $pair 2>/dev/null || break; sleep 0.1; done
grep -q 'demo pair ready' "$T/out" || { cat "$T/out"; echo "FAIL: the pair did not come up"; exit 1; }
get() { python3 -c 'import sys, urllib.request, urllib.error
try: print(urllib.request.urlopen("http://127.0.0.2:8765" + sys.argv[1]).read().decode())
except urllib.error.HTTPError as e: print(e.code)' "$1"; }
fails=0
expect() { [[ "$2" == *"$3"* ]] || { echo "FAIL: $1: $2"; fails=$((fails + 1)); }; }
expect "the page's transport file" "$(get /wt/dev-transport.json)" '"wt_url": "https://10.9.8.7:5433/id/736d6f6b652d7138"'
expect "no exact series' transport file" "$(get /wt/smoke/dev-transport.json)" '404'
expect "the metadata" "$(get /series/metadata)" '"lossy"'
expect "the exact series' metadata" "$(get /series/smoke/metadata)" '"exact"'
expect "the server's root" "$(pgrep -af 'series-server --port 4433 ')" "--root target/demo-pair/root"
expect "the view in the root" "$(readlink target/demo-pair/root/id/736d6f6b652d7138.sbnd)" "/smoke-q8.sbnd"
expect "the exact series in the root" "$(readlink target/demo-pair/root/id/736d6f6b65.sbnd)" "/smoke.sbnd"
for page in http://127.0.0.2:8765 http://127.0.0.1:8765 http://localhost:8765; do
  expect "the server admits the page at $page" "$(pgrep -af "series-server --port 4433 ")" "--allow-origin $page"
done

kill $pair
wait $pair 2>/dev/null || true
sleep 0.5
left=$( (pgrep -af "$T/"; pgrep -af "port 4433 --root target/demo-pair/root") || true)
[[ -z "$left" ]] || { echo "FAIL: left running after the starter stopped: $left"; fails=$((fails + 1)); }
[[ $fails -eq 0 ]] || exit 1
echo "ok: the pair served whole from one server, its one transport file naming the view, and stopped with its starter"
