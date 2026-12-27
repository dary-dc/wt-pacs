#!/usr/bin/env bash
# Every link of the protocol in its order, six rounds each, the rows one file a link.
#   RIG=/path/to/rig SERIES=/path/to/series16 lab/controllers-same-start/run-all.sh [link ...]
set -euo pipefail
cd "$(dirname "$0")/../.."
T="$RIG/target"
ARMS="B=$RIG:$T:--congestion+bbr+--initial-window-bytes+240000,BB=$RIG:$T:--congestion+bbr-bound+--initial-window-bytes+240000"
ARMS="$ARMS,C=$RIG:$T:--congestion+cubic-restart+--initial-window-bytes+240000,C12=$RIG:$T:--congestion+cubic-restart"
for link in "${@:-ord deep w3d w4d wifi l01 l05 l1}"; do
  for l in $link; do
    NODE_PATH="$(npm root -g)" node lab/controllers-same-start/run.mjs --rig "$RIG" --arms "$ARMS" --series "$SERIES" \
      --link "$l" --rounds 6 --out "lab/controllers-same-start/rows/$l.jsonl"
  done
done
