#!/usr/bin/env bash
# The counted runs in order.py's order, each appended to OUT: docs/client/evidence/play-outruns-decode.md §Protocol.
# The hosts are serve.sh's; a 1-core run pins the browser to CPU 0 (taskset), the hosts on all four.
#
#   lab/viewer/play-lag/campaign.sh OUT [ROUNDS [VIEW STEP CORES]]    the cells as order.py takes them
set -euo pipefail
cd "$(dirname "$0")/../../.."
OUT=${1:?usage: campaign.sh OUT [ROUNDS [VIEW STEP CORES]]}
export NODE_PATH=${NODE_PATH:-$(npm root -g)}
python3 lab/viewer/play-lag/order.py "${2:-4}" "${@:3}" | while read -r round tree view step cores; do
  port=8$([[ $tree == release ]] && echo 1 || echo 2)$([[ $view == g8 ]] && echo 1 || echo 2)$([[ $step == 100 ]] && echo 1 || echo 2)
  pin=(); [[ $cores == 1 ]] && pin=(taskset -c 0)
  label="$tree $view $step $cores"
  "${pin[@]}" timeout 900 node lab/viewer/play-lag/run.mjs "http://127.0.0.1:$port" --label "$label" >>"$OUT" \
    || echo "{\"label\": \"$label\", \"void\": true, \"round\": $round}" >>"$OUT"
  echo "$round $label done"
done
