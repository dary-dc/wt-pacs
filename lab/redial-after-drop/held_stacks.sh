#!/usr/bin/env bash
# Lab only, macOS: every thread's stack in Safari's GPU and web content processes while a hold runs (spindump, 4 s),
# then the WebKit log since the round began. Usage: held_stacks.sh stacks|log <dir> <tag> [<since, e.g. 50s>]. docs/client/evidence/where-safari-holds-the-asks.md §15
set -uo pipefail
mode=$1 dir=$2 tag=$3 since=${4:-75s}
mkdir -p "$dir"
if [[ $mode == stacks ]]; then
  for name in com.apple.WebKit.GPU com.apple.WebKit.WebContent; do
    for pid in $(pgrep -f "$name"); do
      sudo spindump "$pid" 4 10 -o "$dir/$tag-${name##*.}-$pid.txt" >> "$dir/$tag-spindump.err" 2>&1 &
    done
  done
  wait
else
  sudo log show --last "$since" --style compact --predicate 'process BEGINSWITH "com.apple.WebKit" OR process == "Safari"' 2>&1 \
    | grep -Ei "unresponsive|sendSync|send - failed|timeout|timed out|terminat|GPUProcess|lost|WebGL|Placeholder|IOSurface" \
    | tail -400 > "$dir/$tag-log.txt"
fi
