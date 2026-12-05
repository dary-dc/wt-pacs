#!/usr/bin/env bash
# LOSSLESS-BACK-M2-REVIEW: LOSSLESS-BACK-M2's press.mjs rerun, parent 873c593f4 and fix 6e822654a side by side, rounds in the opposite orders to the row's.
cd "$(dirname "$0")"
BIN=${BIN:-/tmp/claude-0/tgt/release/series-server}
SB=${SB:-/tmp/claude-0/lb/fixtures/us_cine_smoke/us_cine_smoke.sbnd}
WAIT=${WAIT:-200}
one() {  # ROUND STOP
  NODE_PATH=$(npm root -g) node press.mjs /tmp/claude-0/arm-parent "$BIN" "$SB" "$2" "$WAIT" 8831 4531 > logs/r$1-$2-parent.txt 2>&1 &
  NODE_PATH=$(npm root -g) node press.mjs /tmp/claude-0/lb "$BIN" "$SB" "$2" "$WAIT" 8832 4532 > logs/r$1-$2-fix.txt 2>&1
  wait
  for a in parent fix; do echo "round $1 $a stop $2: $(cat logs/r$1-$2-$a.txt)"; done >> rows.txt
}
for s in ${STOPS1:-300 60 10}; do one 1 $s; done
for s in ${STOPS2:-10 60 300}; do one 2 $s; done
echo DONE >> rows.txt
