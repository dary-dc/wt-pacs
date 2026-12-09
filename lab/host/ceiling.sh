#!/usr/bin/env bash
# ceiling.sh <seconds>: ceiling.py's server on TCP and UDP 4434 for that long, its rows in $RESULTS/server.jsonl.
# 4434 is the pair's exact server; it must not be running (deploy.sh without `pair`): docs/design/lab-host.md §7.
set -euo pipefail
secs=${1:?ceiling.sh <seconds>}
[[ "$secs" =~ ^[0-9]+$ ]] && (( secs <= 3000 )) || { echo "ceiling.sh: seconds, at most 3000"; exit 2; }
if ss -Htuln 'sport = :4434' | grep -q .; then echo "ceiling.sh: 4434 is taken (the pair's exact server?)"; exit 3; fi
echo "serving ${secs} s from $(date -u +%FT%TZ)"
python3 "$(dirname "$0")/ceiling.py" serve --port 4434 --for "$secs" | tee "$RESULTS/server.jsonl"
echo "ended $(date -u +%FT%TZ)"
