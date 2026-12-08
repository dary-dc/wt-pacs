#!/usr/bin/env bash
# Never silent: one line when FILE first grows, a line a minute while it grows, and STOP when it never starts (FIRST s)
# or stops growing (STALL s). Usage: stall.sh FILE [FIRST=60] [STALL=180]
f=$1; first=${2:-60}; stall=${3:-180}; t0=$(date +%s); last=$t0; size=-1; said=0
while true; do
  s=$(stat -c %s "$f" 2>/dev/null || echo 0); now=$(date +%s)
  if [ "$s" != "$size" ]; then [ "$size" -ge 0 ] && last=$now; size=$s; fi
  if [ "$s" -gt 0 ] && [ $((now - said)) -ge 60 ]; then echo "$(date -u +%T) $f: $(wc -l < "$f") lines"; said=$now; fi
  [ "$s" -eq 0 ] && [ $((now - t0)) -gt "$first" ] && { echo "$(date -u +%T) STOP: $f empty $first s after the start"; exit 3; }
  [ "$s" -gt 0 ] && [ $((now - last)) -gt "$stall" ] && { echo "$(date -u +%T) STOP: $f unchanged for $stall s"; exit 4; }
  sleep 5
done
