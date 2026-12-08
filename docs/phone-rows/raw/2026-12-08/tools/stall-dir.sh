#!/usr/bin/env bash
# Never silent, for a script that writes several rows files under DIR: a line a minute with the newest file's lines; STOP when
# nothing under DIR grows for STALL s (after FIRST s at the start). Usage: stall-dir.sh DIR [FIRST=120] [STALL=300]
d=$1; first=${2:-120}; stall=${3:-300}; t0=$(date +%s); last=$t0; size=-1; said=0
while true; do
  s=$(find "$d" -name '*.jsonl' -printf '%s\n' 2>/dev/null | awk '{n+=$1} END {print n+0}'); now=$(date +%s)
  [ "$s" != "$size" ] && { [ "$size" -ge 0 ] && last=$now; size=$s; }
  if [ $((now - said)) -ge 60 ]; then f=$(find "$d" -name '*.jsonl' -printf '%T@ %p\n' 2>/dev/null | sort -n | tail -1 | cut -d' ' -f2); echo "$(date -u +%T) ${f#$d/}: $( [ -n "$f" ] && wc -l < "$f") lines"; said=$now; fi
  [ "$s" -eq 0 ] && [ $((now - t0)) -gt "$first" ] && { echo "$(date -u +%T) STOP: no rows under $d $first s after the start"; exit 3; }
  [ "$s" -gt 0 ] && [ $((now - last)) -gt "$stall" ] && { echo "$(date -u +%T) STOP: nothing under $d grew for $stall s"; exit 4; }
  sleep 5
done
