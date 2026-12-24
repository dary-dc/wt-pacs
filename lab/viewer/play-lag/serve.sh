#!/usr/bin/env bash
# The measurement's hosts, until Ctrl-C: docs/client/evidence/play-outruns-decode.md §Protocol
#   one series-server per series (each view, the exact series), loopback; one page host per tree, view and step:
#   8TVS: T 1 the release, 2 this branch; V 1 the view at G 8, 2 at G 1; S 1 100 ms a step, 2 200 ms (frameTimeMs)
#
#   lab/viewer/play-lag/serve.sh DIR ID RELEASE     DIR as scripts/demo-series.sh wrote it; RELEASE the release's tree
set -euo pipefail
cd "$(dirname "$0")/../../.."
DIR=${1:?usage: serve.sh DIR ID RELEASE}
ID=${2:?usage: serve.sh DIR ID RELEASE}
RELEASE=$(cd "${3:?usage: serve.sh DIR ID RELEASE}" && pwd)
RUN=target/play-lag
mkdir -p "$RUN"
./server/scripts/gen_dev_cert.sh --if-needed
cert=$(python3 -c 'import json; print(json.load(open("client/dev-transport.json"))["cert_sha256"])')
file() { printf '{"wt_url": "https://127.0.0.1:%s/", "ws_url": "wss://127.0.0.1:%s/", "cert_sha256": "%s"}\n' "$2" "$2" "$cert" >"$RUN/$1.json"; }
file g8 4441; file g1 4442; file exact 4443
# The lab's copy of each view's metadata, its step named: the cine's period, the page's only reader of it.
for v in g8 g1; do for ms in 100 200; do
  python3 -c 'import json, sys; m = json.load(open(sys.argv[1])); m["frameTimeMs"] = float(sys.argv[2]); json.dump(m, open(sys.argv[3], "w"))' \
    "$DIR/$ID-q8-$v.metadata.json" "$ms" "$RUN/$v-$ms.metadata.json"
done; done
EXACT=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["exactSeries"])' "$DIR/$ID-q8-g8.metadata.json")

trap 'trap - EXIT; kill $(jobs -p) 2>/dev/null; wait' EXIT INT TERM
serve=(--cert-pem server/dev-cert/cert.pem --key-pem server/dev-cert/key.pem)
pages=()
for t in 1 2; do for v in 1 2; do for s in 1 2; do pages+=("8$t$v$s"); done; done; done
for p in "${pages[@]}"; do serve+=(--allow-origin "http://127.0.0.1:$p"); done
target/release/series-server --port 4441 --series "$DIR/$ID-q8-g8.sbnd" "${serve[@]}" >"$RUN/g8.log" 2>&1 &
target/release/series-server --port 4442 --series "$DIR/$ID-q8-g1.sbnd" "${serve[@]}" >"$RUN/g1.log" 2>&1 &
target/release/series-server --port 4443 --series "$DIR/$EXACT.sbnd" "${serve[@]}" >"$RUN/exact.log" 2>&1 &
for p in "${pages[@]}"; do
  tree=$([[ ${p:1:1} == 1 ]] && echo "$RELEASE" || pwd)
  v=$([[ ${p:2:1} == 1 ]] && echo g8 || echo g1)
  ms=$([[ ${p:3:1} == 1 ]] && echo 100 || echo 200)
  # The tap is the lab's, so the release's tree is lent this branch's copy of it.
  [[ $tree == "$(pwd)" ]] || { mkdir -p "$tree/lab/viewer/play-lag" && cp lab/viewer/play-lag/{tap,view-worker}.js "$tree/lab/viewer/play-lag/"; }
  python3 "$tree/server/dev-server.py" --port "$p" --metadata "$RUN/$v-$ms.metadata.json" --transport "$RUN/$v.json" \
    --exact-metadata "$DIR/$EXACT.metadata.json" --exact-transport "$RUN/exact.json" >"$RUN/host-$p.log" 2>&1 &
done
until [[ $(grep -l transport= "$RUN"/{g8,g1,exact}.log 2>/dev/null | wc -l) -eq 3 ]] && [[ $(grep -l port= "$RUN"/host-8*.log 2>/dev/null | wc -l) -eq 8 ]]; do
  [[ $(jobs -pr | wc -l) -eq 11 ]] || { tail -n 5 "$RUN"/*.log >&2; exit 1; }
  sleep 0.2
done
echo "play-lag hosts ready: ${pages[*]} (logs in $RUN/)"
wait -n
tail -n 5 "$RUN"/*.log >&2
exit 1
