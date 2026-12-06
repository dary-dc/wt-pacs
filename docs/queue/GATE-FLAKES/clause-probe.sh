#!/usr/bin/env bash
# clause-probe.sh REPS LIST OUT: each clause of the ts dispatch rig alone, 4 pages at a time, one busy loop beside.
S=$(dirname "$0"); cd /home/user/wt-pacs
export NODE_PATH=$(npm root -g) PROBE_MS=8000
source client/contract/browser_env.sh; require_browser; start_static $S/static.log
(while :; do :; done) & SP=$!
trap 'kill $SP $STATIC 2>/dev/null' EXIT
: > "$3"
for rep in $(seq "$1"); do
  pids=()
  for c in $(cat "$2"); do
    ( r=$(node client/contract/drive_probe.cjs "http://127.0.0.1:$PORT/client/contract/page.html?rig=dispatch&client=ts&only=$c" 2>&1 >/dev/null | grep -E "PROBE all|FAIL" | tr '\n' ' '); echo "$rep $c $r" | cut -c1-300 >> "$3" ) & pids+=($!)
    if ((${#pids[@]} == 4)); then wait "${pids[@]}"; pids=(); fi
  done
  wait "${pids[@]}"
done
