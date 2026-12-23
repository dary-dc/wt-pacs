#!/usr/bin/env bash
# The registered order of docs/client/evidence/dav1d-fetched-on-need.md §2026-12-22: each round, the routes, series and
# arms (a, its A/A copy aa, c) each in an order drawn from SEED and the round; one JSON row a load, appended to OUT.
#
#   DIR=demo-series ARMS=/tmp/arms lab/dav1d-fetch/run.sh OUT [FIRST_ROUND [LAST_ROUND]]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT=$1 FIRST=${2:-1} LAST=${3:-9} SEED=20261222
SERIES="dbts_a1-q8-g8-cut dbts_b1-q8-g8"
LINK="--delay-ms 30 --rate-kbit 20000 --queue-pkts 1000"
for round in $(seq "$FIRST" "$LAST"); do
  python3 -c '
import random, sys
seed, rnd, series = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3].split()
r = random.Random(seed * 100 + rnd)
for route in r.sample(["accepted", "refused", "failed"], 3):
    for s in r.sample(series, len(series)):
        for arm in r.sample(["a", "aa", "c"], 3):
            print(route, s, arm)' "$SEED" "$round" "$SERIES" |
  while read -r route id arm; do
    row=$(node "$HERE/cells.mjs" "$ARMS/$arm" "$DIR" "$id" --route "$route" --link "$LINK" </dev/null || echo '{"error":"driver exited"}')
    echo "{\"round\":$round,\"arm\":\"$arm\",\"at\":\"$(date -u +%FT%TZ)\",\"run\":$row}" >>"$OUT"
  done
done
