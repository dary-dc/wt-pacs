#!/usr/bin/env bash
# LOSSLESS-BACK-M2: parent and fix side by side (each its own browser and server port), stops of 10, 60 and 300 s, two rounds in opposite orders.
cd "$(dirname "$0")"
BIN=${BIN:-/home/user/tgt/release/series-server}
SB=${SB:-/home/user/lb/fixtures/us_cine_smoke/us_cine_smoke.sbnd}
WAIT=${WAIT:-200}
one() {  # ROUND STOP
  NODE_PATH=$(npm root -g) node press.mjs /home/user/arm-parent "$BIN" "$SB" "$2" "$WAIT" 8821 4521 > logs/r$1-$2-parent.txt 2>&1 &
  NODE_PATH=$(npm root -g) node press.mjs /home/user/arm-fix "$BIN" "$SB" "$2" "$WAIT" 8822 4522 > logs/r$1-$2-fix.txt 2>&1
  wait
  for a in parent fix; do echo "round $1 $a: $(cat logs/r$1-$2-$a.txt)"; done >> rows.txt
}
mkdir -p logs
for s in 10 60 300; do one 1 $s; done
for s in 300 60 10; do one 2 $s; done
echo DONE >> rows.txt
