#!/usr/bin/env bash
# P F F P P F F P, one round each, each arm from its own work tree.
set -u
for arm in P F F P P F F P; do
  [[ $arm == P ]] && w=/tmp/wt-parent out=/tmp/wo/rows-parent.jsonl || { w=/tmp/wt-fix; out=/tmp/wo/rows-change.jsonl; }
  echo "$(date -u +%H:%M:%S) $arm"
  (cd $w && CARGO_TARGET_DIR=/tmp/wt-target NODE_PATH=$(npm root -g) node lab/waste-client/count.mjs --series /tmp/wo/ct/ct.sbnd --rounds 1 --out $out) 2>&1 | tail -3
done
echo "run done $(date -u +%H:%M:%S)"
