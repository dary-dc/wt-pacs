#!/usr/bin/env bash
# cool.sh LOG FIRST_C NEXT_C: hold the host's next arm switch until the phone is at FIRST_C (the cell's first block), then
# after each block's exit until NEXT_C, tenths of a degree (330 = 33.0 °C). Ends at the cell's DONE line.
A=/home/dardev/opt/platform-tools/adb LAB=${LAB:?LAB}
log=$1 limit=$2 next=$3
hold() { ssh -o BatchMode=yes "$LAB" "sudo $1 /tmp/sitting-ranked/hold"; }
cool() { until t=$($A shell dumpsys battery 2>/dev/null | awk '/^  temperature/{print $2}'); [[ -n $t && $t -le $1 ]]; do sleep 15; done; hold "rm -f"; echo "$(date -u +%T) released at $t"; }
hold touch; echo "$(date -u +%T) hold until $limit"; cool "$limit"
seen=0
while ! grep -q "CELL .* DONE" "$log" 2>/dev/null; do
  n=$(grep -c " exit " "$log" 2>/dev/null); n=${n:-0}
  if ((n > seen)); then seen=$n; hold touch; echo "$(date -u +%T) block $n ended, hold until $next"; cool "$next"; fi
  sleep 5
done
hold "rm -f"; echo "$(date -u +%T) cell done, no hold"
