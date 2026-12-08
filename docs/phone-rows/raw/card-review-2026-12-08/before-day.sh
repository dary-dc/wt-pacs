export PATH=/tmp/claude-0/stub:$PATH
R=/tmp/claude-0/round/R
export BUILD=$R/main/ingest/.build DATA=$R/main/lab/av1/data SERIES=$R/series ROWS=$R/rows
miss=; for t in git cargo node npm python3 cmake ninja meson nasm adb; do command -v $t >/dev/null || miss="$miss $t"; done
[ -z "$miss" ] && echo "tools: ok" || echo "install first:$miss"
( set -euo pipefail; [ -z "$miss" ]               # stops at the first failure; safe to run again
[ -d "$R/main" ] || git clone https://github.com/dary-dc/wt-pacs.git "$R/main"
cd "$R/main"
for b in hardware-table cache-cold-read us-element revisit-cost held-writes preview-vs-preview window-size-trade; do
  [ -d "$R/wt-$b" ] || { git fetch origin claude/$b && git worktree add "$R/wt-$b" origin/claude/$b; }; done
mkdir -p "$ROWS"
echo "STEP tools.sh $(date -u +%T)"
ingest/tools.sh                                   # into $BUILD: aom, dav1d, OpenJPH (cmake, ninja, meson, nasm; ~2 min here)
echo "STEP demo-series $(date -u +%T)"
[ -f "$SERIES/dbts_b1-q8-g8.sbnd" ] || scripts/demo-series.sh "$SERIES" dbts_b1   # fetches into $DATA; dbts_b1, -level, -q8-g1, -q8-g8
echo "STEP builds $(date -u +%T)"
for b in revisit-cost held-writes window-size-trade; do (cd "$R/wt-$b" &&
  cargo build --release -p series-server -p pack-series && bash client/transport/ts/build.sh && server/scripts/gen_dev_cert.sh); done
(cd "$R/wt-preview-vs-preview" && cargo build --release -p series-server --features telemetry && bash client/transport/ts/build.sh)
echo "STEP units $(date -u +%T)"
P=$R/main/lab/av1/.venv/bin/python                # numpy, pydicom and xxhash: the venv demo-series.sh's fetch made
$P -c 'import numpy, pydicom, xxhash'
(cd "$R/wt-hardware-table" && $P lab/devices/make_cost_units.py "$BUILD" && $P lab/devices/make_dbt_units.py "$BUILD" "$DATA/dbts_b1")
echo "STEP end $(date -u +%T)"
)
echo "exit $?"
